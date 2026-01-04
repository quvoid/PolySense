from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.db.base import AsyncSessionLocal
from src.db.models import Wallet, Position
from src.models.types import Trade
import logging

logger = logging.getLogger(__name__)

class WalletAnalyzer:
    """
    Intelligence service that tracks wallet positions, calculates average entry prices,
    and monitors trading performance.
    """
    
    async def process_trade(self, trade: Trade):
        """
        Updates wallet metrics based on a new trade execution.
        Unawaited to ensure calling loop (Monitor) remains responsive.
        """
        try:
            async with AsyncSessionLocal() as session:
                async with session.begin():
                    # Process Maker Side
                    await self._update_position(session, trade.maker_address, trade.market_id, trade.asset_id, 
                                                trade.price, trade.size, trade.side, is_maker=True)

                    # Process Taker Side
                    await self._update_position(session, trade.taker_address, trade.market_id, trade.asset_id,
                                                trade.price, trade.size, trade.side, is_maker=False)
        except Exception as e:
            logger.error(f"Error processing wallet intelligence for trade {trade.id}: {e}", exc_info=True)

    async def _update_position(self, session: AsyncSession, address: str, market_id: str, asset_id: str, 
                               price: float, size: float, side: str, is_maker: bool):
        # 1. Fetch Position
        result = await session.execute(
            select(Position).where(Position.wallet_address == address, Position.market_id == market_id)
        )
        # Use first() instead of scalar_one_or_none handles duplicates by picking one.
        # Ideally we'd dedupe the DB, but this prevents the crash.
        position = result.scalars().first()
        
        if not position:
            position = Position(
                wallet_address=address,
                market_id=market_id,
                asset_id=asset_id,
                avg_entry_price=0.0,
                current_size=0.0,
                realized_pnl=0.0
            )
            session.add(position)
        
        # 2. Update Logic
        # Simplification: TREAT BUY as ADDING to position, SELL as REDUCING
        # Real logic depends on "outcome" (Yes/No), but we treat asset generic here.
        
        # Determine if this trade increases or decreases exposure
        # For simplicity in this MVP: BUY = +Size, SELL = -Size
        
        if side == "BUY":
            # Weighted Average Entry Price
            # New Avg = ((OldQty * OldAvg) + (NewQty * NewPrice)) / (OldQty + NewQty)
            total_value = (position.current_size * position.avg_entry_price) + (size * price)
            new_size = position.current_size + size
            position.avg_entry_price = total_value / new_size if new_size > 0 else 0.0
            position.current_size = new_size
            
        elif side == "SELL":
            # Realize PnL
            # PnL = (ExitPrice - EntryPrice) * QtySold
            pnl = (price - position.avg_entry_price) * size
            position.realized_pnl += pnl
            position.current_size = max(0, position.current_size - size)
            
            # Update Wallet Global Profit
            wallet_result = await session.execute(select(Wallet).where(Wallet.address == address))
            wallet = wallet_result.scalar_one_or_none()
            if wallet:
                wallet.profit_usdc += pnl

    async def get_metrics(self, address: str) -> dict:
        """
        Returns calculated metrics for a wallet.
        """
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(Wallet).where(Wallet.address == address))
            wallet = result.scalar_one_or_none()
            if not wallet:
                return {}
            
            # Simple winrate (placehoder)
            # In future: wins / (wins + losses) based on realized pnl events
            return {
                "profit_usdc": wallet.profit_usdc,
                "win_rate": wallet.win_rate, # Currently 0 until resolution logic added
                "risk_score": wallet.risk_score
            }
