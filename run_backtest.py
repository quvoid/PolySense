import asyncio
import sys
import logging
from src.services.backtest import Backtester

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

async def main():
    backtester = Backtester()
    
    print("\n" + "="*50)
    print(" Running PolySense Backtest Simulation")
    print("="*50 + "\n")
    
    report = await backtester.run(limit=100)
    
    print("\n" + "="*50)
    print(" Backtest Results")
    print("="*50)
    print(f"Initial Balance: ${report['initial_balance']:.2f}")
    print(f"Final Balance:   ${report['final_balance']:.2f}")
    print(f"Total Trades:    {report['total_trades']}")
    print(f"Win Rate:        {report['win_rate']:.1f}%")
    print(f"Total PnL:       ${report['total_pnl']:.2f}")
    print("="*50 + "\n")

if __name__ == "__main__":
    asyncio.run(main())
