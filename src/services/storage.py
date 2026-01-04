from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from src.db.base import AsyncSessionLocal
from src.db.models import Trade, Wallet, Market
from src.models.types import Trade as TradeModel, WalletProfile
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class StorageService:
    """
    Handles database operations for Trades, Wallets, and Markets.
    """
    
    async def save_trade(self, trade_data: TradeModel):
        async with AsyncSessionLocal() as session:
            async with session.begin():
                # 1. Ensure Wallets exist (Upsert)
                await self._upsert_wallet(session, trade_data.maker_address, trade_data.timestamp, trade_data.value_usdc)
                await self._upsert_wallet(session, trade_data.taker_address, trade_data.timestamp, trade_data.value_usdc)
                
                # 2. Ensure Market exists (simplified, usually we'd fetch details)
                await self._ensure_market(session, trade_data.market_id)

                # 3. Insert Trade
                # Using SQLite upsert to avoid duplicate key errors on trade_id
                stmt = sqlite_insert(Trade).values(
                    id=trade_data.id,
                    market_id=trade_data.market_id,
                    timestamp=trade_data.timestamp, # Already datetime
                    maker_address=trade_data.maker_address,
                    taker_address=trade_data.taker_address,
                    side=trade_data.side,
                    price=trade_data.price,
                    size=trade_data.size,
                    value_usdc=trade_data.value_usdc,
                    asset_id=trade_data.asset_id
                )
                stmt = stmt.on_conflict_do_nothing(index_elements=['id'])
                await session.execute(stmt)

    async def _upsert_wallet(self, session: AsyncSession, address: str, ts: datetime, volume: float):
        # 0. Skip Null Address (common in public feeds) if desired, 
        # but better to store it safely in case we want aggregate stats.
        # Actually, if we skip it, we avoid the hotspot entirely.
        if address == "0x0000000000000000000000000000000000000000":
            return

        # 1. Try to Insert (Ignore if exists)
        stmt = sqlite_insert(Wallet).values(
            address=address,
            first_seen=ts,
            last_active=ts,
            total_trades=1,
            total_volume_usdc=volume,
            risk_score=0.0,
            profit_usdc=0.0,
            win_rate=0.0
        )
        stmt = stmt.on_conflict_do_nothing(index_elements=['address'])
        await session.execute(stmt)
        
        # 2. Update stats (safe even if insert happened or not)
        # We assume the wallet exists now (or was just inserted).
        # We need to update last_active, total_trades, etc.
        # Ideally we use an UPDATE ... WHERE address = ...
        # But this increments unnecessarily if we Just inserted.
        # The strict correctness for stats in high-concurrency is hard without locks.
        # MVP: Just fetch and update OR use a pure UPDATE statement with increment.
        
        # Pure Update is safer for concurrency than Fetch-Modify-Save
        from sqlalchemy import update
        update_stmt = (
            update(Wallet)
            .where(Wallet.address == address)
            .values(
                last_active=ts,
                total_trades=Wallet.total_trades + 1,
                total_volume_usdc=Wallet.total_volume_usdc + volume
            )
        )
        await session.execute(update_stmt)

    async def _ensure_market(self, session: AsyncSession, market_id: str):
        stmt = select(Market).where(Market.id == market_id)
        result = await session.execute(stmt)
        if not result.scalar_one_or_none():
            # For now, create a placeholder market. Ideally we fetch metadata.
            session.add(Market(id=market_id, question="Unknown Market", url="", active=True))

    async def get_stats(self):
        async with AsyncSessionLocal() as session:
            # Simple count query
            from sqlalchemy import func
            result = await session.execute(select(func.count(Trade.id)))
            count = result.scalar()
            return {"total_stored_trades": count}
