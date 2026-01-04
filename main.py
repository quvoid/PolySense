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
    # client = MockPolymarketClient() 
    from src.clients.real_client import RealPolymarketClient
    client = RealPolymarketClient()
    
    # Pre-fetch markets to populate ID map
    logger.info("Fetching active markets from CLOB...")
    markets = await client.get_markets()
    
    # Extract asset IDs for subscription
    # We need to map all outcome tokens
    asset_ids = []
    for m in markets:
        asset_ids.extend(m.outcome_ids)
        
    # Limit to e.g., 50 assets to prevent massive sub message
    asset_ids = asset_ids[:50]
    
    # We need to pass these to monitor or client to subscribe
    # The monitor logic calls client.get_trades usually, or streams.
    # The client needs to be subscribed.
    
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
        poll_interval=1.0, # Faster polling/streaming
        max_memory_trades=1000
    )
    
    # Hack: Pre-subscribe in background or right here
    # Since RealPolymarketClient.stream_trades handles connection,
    # we should ideally inject the subscription list into the client
    # so it sends it ON CONNECT.
    # Let's add a property or method to Client to store "to_subscribe" list.
    # Modifying Client slightly next step or assuming manual sub works if loop starts.
    # But Monitor.start() calls _fetch_and_process which iterates stream.
    # So we must queue subscription.
    
    # Quick fix: Send subscription just after start? No, loop blocks.
    # Solution: We will subclass or modify RealClient to accept `initial_asset_ids` in init/set.
    
    client.subscription_targets = asset_ids
    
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
