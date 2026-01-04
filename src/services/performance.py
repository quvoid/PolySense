import csv
import logging
from typing import List
from datetime import datetime
from sqlalchemy import select, func, desc
from src.db.base import AsyncSessionLocal
from src.db.models import Wallet, Trade
from src.models.performance import DailyPerformance, WalletROI

logger = logging.getLogger(__name__)

class PerformanceService:
    """
    Analytics service for tracking system and wallet performance.
    """
    
    async def get_top_wallets(self, limit: int = 20) -> List[WalletROI]:
        """
        Returns top wallets by ROI (Profit / Volume).
        """
        async with AsyncSessionLocal() as session:
            # Filter for wallets with significant volume (> $100) to avoid skewed ROI
            stmt = (
                select(Wallet)
                .where(Wallet.total_volume_usdc > 100)
                .order_by(desc(Wallet.profit_usdc))
                .limit(limit)
            )
            result = await session.execute(stmt)
            wallets = result.scalars().all()
            
            roi_list = []
            for w in wallets:
                roi = (w.profit_usdc / w.total_volume_usdc * 100) if w.total_volume_usdc > 0 else 0
                roi_list.append(WalletROI(
                    address=w.address,
                    total_volume=w.total_volume_usdc,
                    total_profit=w.profit_usdc,
                    roi_percent=roi,
                    win_rate=w.win_rate
                ))
                
            # Sort by ROI explicitly if needed, but Profit sort is usually good enough for "Top"
            return roi_list

    async def get_daily_system_stats(self) -> List[DailyPerformance]:
        """
        Aggregates stats (MVP: since we don't have historical snapshots, 
        we aggregate current totals as 'Today').
        """
        async with AsyncSessionLocal() as session:
            # Sum of all wallet profits
            total_profit = await session.scalar(select(func.sum(Wallet.profit_usdc))) or 0.0
            total_trades = await session.scalar(select(func.count(Trade.id)))
            active_wallets = await session.scalar(select(func.count(Wallet.address)))
            
            # Return as single day for MVP
            return [DailyPerformance(
                date=datetime.utcnow().date(),
                total_pnl=total_profit,
                trade_count=total_trades,
                active_wallets=active_wallets
            )]

    async def export_report(self, filename: str = "performance_report.csv"):
        """
        Generates a CSV report of top wallets.
        """
        wallets = await self.get_top_wallets(limit=100)
        
        with open(filename, mode='w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Address", "Volume ($)", "Profit ($)", "ROI (%)", "Win Rate"])
            
            for w in wallets:
                writer.writerow([
                    w.address,
                    f"{w.total_volume:.2f}",
                    f"{w.total_profit:.2f}",
                    f"{w.roi_percent:.2f}",
                    f"{w.win_rate:.2f}"
                ])
        
        logger.info(f"Exported performance report to {filename}")
