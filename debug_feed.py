import asyncio
import logging
import sys
from src.clients.polymarket import PolymarketClient
from src.utils.logger import setup_logger

# Enforce policy like main.py
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

setup_logger()
logger = logging.getLogger("DebugFeed")

async def main():
    logger.info("Initializing Polymarket Client...")
    client = PolymarketClient()
    
    try:
        # Fetching with the same params as monitor
        logger.info("Fetching recent trades...")
        trades = await client.get_recent_trades(limit=5)
        logger.info(f"Retrieved {len(trades)} trades.")
    except Exception as e:
        logger.error(f"Verification failed: {e}", exc_info=True)
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(main())
