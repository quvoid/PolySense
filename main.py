import asyncio
import logging
import signal
from src.utils.logger import setup_logger
from config.settings import settings
from src.clients.polymarket import PolymarketClient
from src.clients.mock_client import MockPolymarketClient
from src.services.monitor import TradeMonitor
from src.services.storage import StorageService
from src.services.analyzer import WalletAnalyzer
from src.services.signal_engine import SignalEngine
from src.services.alerts import DiscordAlertService
from src.db.init import init_db

setup_logger()
logger = logging.getLogger("PolySense.Main")

async def shutdown(monitor, client):
    logger.info("Shutdown signal received.")
    await monitor.stop()
    await client.close()
    logger.info("Shutdown complete.")

async def main():
    setup_logger()
    logger.info("Initializing PolySense...")
    logger.info(f"Environment: {settings.ENV}")
    
    # Initialize Database
    await init_db()
    
    # Initialize Core Components
    # client = PolymarketClient()
    client = MockPolymarketClient() # Usage of Mock Client for dev without keys
    storage = StorageService()
    analyzer = WalletAnalyzer()
    signal_engine = SignalEngine()
    
    alert_service = None
    if settings.DISCORD_WEBHOOK_URL:
        logger.info("Initializing Discord Alert Service...")
        alert_service = DiscordAlertService(webhook_url=settings.DISCORD_WEBHOOK_URL)
        
    monitor = TradeMonitor(
        client=client, 
        storage=storage, 
        analyzer=analyzer, 
        signal_engine=signal_engine, 
        alert_service=alert_service,
        poll_interval=2, 
        max_memory_trades=1000
    )
    
    # Start Services
    await monitor.start()
    
    logger.info("PolySense is running. Press Ctrl+C to stop.")
    
    try:
        while True:
            await asyncio.sleep(1)
    except asyncio.CancelledError:
        pass
    finally:
        await shutdown(monitor, client)

if __name__ == "__main__":
    import sys
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
