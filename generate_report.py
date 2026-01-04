import asyncio
import sys
import logging
from src.services.performance import PerformanceService

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

async def main():
    service = PerformanceService()
    
    print("\n" + "="*50)
    print(" Generating Performance Report ")
    print("="*50 + "\n")
    
    # 1. System Stats
    stats = await service.get_daily_system_stats()
    today = stats[0]
    print(f"Active Wallets: {today.active_wallets}")
    print(f"Total Trades:   {today.trade_count}")
    print(f"System Net PnL: ${today.total_pnl:.2f}")
    
    # 2. Export CSV
    print("\nExporting Top Wallets to CSV...")
    await service.export_report("performance_report.csv")
    print("Done. Check 'performance_report.csv'.")
    print("\n" + "="*50)

if __name__ == "__main__":
    asyncio.run(main())
