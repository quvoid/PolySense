import asyncio
import logging
from typing import Set, List, Optional
from collections import deque
from src.clients.polymarket import PolymarketClient
from src.models.types import Trade, WalletProfile
from src.services.storage import StorageService
from src.services.analyzer import WalletAnalyzer
from src.services.signal_engine import SignalEngine
from src.services.alerts import DiscordAlertService
from src.db.base import AsyncSessionLocal
from src.db.models import Wallet
from sqlalchemy import select

logger = logging.getLogger(__name__)

class TradeMonitor:
    """
    Service to continuously poll for new trades, deduplicate them, and maintain
    a sliding window of recent activity.
    """
    def __init__(self, 
                 client: PolymarketClient, 
                 storage: Optional[StorageService] = None,
                 analyzer: Optional[WalletAnalyzer] = None,
                 signal_engine: Optional[SignalEngine] = None,
                 alert_service: Optional[DiscordAlertService] = None,
                 poll_interval: float = 2.0,
                 max_memory_trades: int = 1000):
        self.client = client
        self.storage = storage
        self.analyzer = analyzer
        self.signal_engine = signal_engine
        self.alert_service = alert_service
        self.poll_interval = poll_interval
        self._stop_event = asyncio.Event()
        
        # In-memory storage
        self.seen_trade_ids: Set[str] = set()
        self.trades: deque[Trade] = deque(maxlen=max_memory_trades)
        
        self._running_task: Optional[asyncio.Task] = None

    async def start(self):
        """
        Starts the polling loop in a background task.
        """
        if self._running_task and not self._running_task.done():
            logger.warning("Monitor is already running.")
            return

        self._stop_event.clear()
        self._running_task = asyncio.create_task(self._loop())
        logger.info("Trade Monitor started.")

    async def stop(self):
        """
        Signals the loop to stop and waits for it to finish.
        """
        logger.info("Stopping Trade Monitor...")
        self._stop_event.set()
        if self._running_task:
            try:
                await self._running_task
            except asyncio.CancelledError:
                pass
            self._running_task = None
        logger.info("Trade Monitor stopped.")

    async def _loop(self):
        """
        Main loop dispatcher.
        """
        if hasattr(self.client, 'stream_trades'):
            logger.info("Using Streaming Mode")
            await self._streaming_loop()
        else:
            logger.info("Using Polling Mode")
            await self._polling_loop()

    async def _streaming_loop(self):
        """
        The main infinite streaming loop.
        """
        try:
            async for trade in self.client.stream_trades():
                if self._stop_event.is_set():
                    break
                await self._process_trades([trade])
        except asyncio.CancelledError:
            logger.info("Streaming loop cancelled.")
        except Exception as e:
            logger.error(f"Stream error: {e}", exc_info=True)
        finally:
            logger.info("Streaming loop finished.")

    async def _polling_loop(self):
        """
        The main infinite polling loop.
        """
        while not self._stop_event.is_set():
            try:
                await self._fetch_and_process()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Unexpected error in monitor loop: {e}", exc_info=True)
                # Brief sleep backoff on error to avoid rapid failure loops
                await asyncio.sleep(5)
            
            # Wait for next poll interval
            # We use wait_for to allow immediate interruption if stop is set
            try:
                await asyncio.wait_for(self._stop_event.wait(), timeout=self.poll_interval)
            except asyncio.TimeoutError:
                continue # Timeout means time to poll again

    async def _fetch_and_process(self):
        """
        Fetches trades, filters duplicates, and updates state.
        """
        logger.info("Polling for trades...") 
        raw_trades = await self.client.get_recent_trades(limit=50)
        
        if not raw_trades:
            logger.info("No trades fetched from API.")
            return

        new_trades = []
        for trade in raw_trades:
            if trade.id not in self.seen_trade_ids:
                self.seen_trade_ids.add(trade.id)
                new_trades.append(trade)
                self.trades.append(trade) # Add to internal sliding window
                
                # Prune seen_ids set if it gets too large to prevent memory leak
                # (Simple strategy: if set > 2*maxlen, remove diff)
                # For now, we trust the deque implicitly, but let's keep it simple.
        
        if new_trades:
            logger.info(f"Monitor: Processed {len(new_trades)} new trades. Total in memory: {len(self.trades)}")
            await self._process_trades(new_trades)

    async def _process_trades(self, trades: List[Trade]):
        """
        Shared logic for processing a batch of trades.
        """
        for t in trades:
            if self.storage:
                await self.storage.save_trade(t)
            if self.analyzer:
                await self.analyzer.process_trade(t)
            
            if self.signal_engine:
                # We need the wallet object for rules like FreshWhale
                # Ideally analyzer handles this, but for loose coupling we fetch here or reuse
                # For MVP, let's just fetch simplified or rely on what we have.
                async with AsyncSessionLocal() as session:
                    result = await session.execute(select(Wallet).where(Wallet.address == t.maker_address))
                    maker_wallet = result.scalar_one_or_none()
                    
                    # Process Maker (most interesting typically)
                    signal = await self.signal_engine.process_trade(t, maker_wallet)
                    
                    if signal and self.alert_service:
                        market_slug = t.slug
                        if not market_slug:
                            market = await self.client.get_market(t.market_id)
                            market_slug = market.slug if market else None
                        
                        await self.alert_service.send_alert(signal, t, maker_wallet, market_slug)
            
            # Simple log - just log the trade being processed if it's a single stream
            logger.debug(f"Processed trade: {t.value_usdc:.2f} on {t.market_id[:10]}")

        if trades:
            latest = trades[-1]
            
            # Resolve Market Question for readability
            market_label = latest.market_id[:10]
            if hasattr(self.client, 'get_market_metadata'):
                # Check cache first if we implemented one, or just fetch
                # For now, simplistic fetch for the log
                try:
                    question = await self.client.get_market_metadata(latest.market_id)
                    if question:
                        market_label = f"'{question}'"
                except Exception:
                    pass

            logger.info(f"Latest: {latest.side} ${latest.value_usdc:.2f} on market {market_label}...")

    def get_snapshot(self) -> List[Trade]:
        """
        Returns a copy of the current in-memory trades.
        """
        return list(self.trades)
