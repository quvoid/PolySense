import asyncio
import aiohttp
import logging
import json
import time
from typing import List, AsyncGenerator, Dict, Optional
from src.models.types import Market, Trade
from src.clients.polymarket import PolymarketClient

logger = logging.getLogger(__name__)

class RealPolymarketClient(PolymarketClient):
    """
    Client for interacting with real Polymarket Data (CLOB API + WS).
    """
    HTTP_URL = "https://clob.polymarket.com"
    WS_URL = "wss://ws-subscriptions-clob.polymarket.com/ws/market"
    
    def __init__(self):
        self._session: Optional[aiohttp.ClientSession] = None
        self._ws: Optional[aiohttp.ClientWebSocketResponse] = None
        self._markets: Dict[str, Market] = {} # token_id -> Market
        self._asset_to_market_map: Dict[str, str] = {} # asset_id -> market_id
        self.subscription_targets: List[str] = []
        
    async def get_markets(self) -> List[Market]:
        """
        Fetches top active markets from CLOB API.
        """
        url = f"{self.HTTP_URL}/sampling-simplified-markets"
        markets = []
        try:
            if not self._session:
                self._session = aiohttp.ClientSession()
                
            async with self._session.get(url) as resp:
                if resp.status != 200:
                    logger.error(f"Failed to fetch markets: {resp.status}")
                    return []
                
                data = await resp.json()
                # data is usually a list of objects or dict with 'data'
                raw_markets = data.get('data', []) if isinstance(data, dict) else data
                
                for m in raw_markets:
                    # Simplify: we just need ID and outcomes
                    # Structure varies, let's look for tokens
                    tokens = m.get('tokens', [])
                    if not tokens:
                        continue
                        
                    # We treat each token as a simplified "Market" for our Monitor purposes
                    # or map the parent market.
                    # Let's map the parent market.
                    market_id = m.get('condition_id') # or question_id or asset_id?
                    if not market_id: continue

                    question = m.get('question', 'Unknown Market')
                    slug = m.get('market_slug', 'unknown-market')
                    
                    market = Market(
                        id=market_id,
                        condition_id=market_id,
                        slug=slug,
                        question=question,
                        outcomes=[t.get('outcome', 'Yes') for t in tokens],
                        outcome_ids=[t.get('token_id') for t in tokens if t.get('token_id')]
                    )
                    markets.append(market)
                    
                    # Store mappings
                    self._markets[market_id] = market
                    for t in tokens:
                        tid = t.get('token_id')
                        if tid:
                            self._asset_to_market_map[tid] = market_id
                            
                logger.info(f"Loaded {len(markets)} markets from CLOB.")
                return markets
                
        except Exception as e:
            logger.error(f"Error fetching markets: {e}")
            return []

    async def subscribe(self, asset_ids: List[str]):
        """
        Subscribes to WS for specific assets.
        """
        if not self._ws:
            logger.warning("WS not connected, cannot subscribe.")
            return

        # Chunk subscriptions if needed, but for now send one batch
        msg = {
            "type": "Market",
            "assets_ids": asset_ids,
            "action": "subscribe"
        }
        await self._ws.send_json(msg)
        logger.info(f"Subscribed to {len(asset_ids)} assets.")

    async def get_trades(self, market_id: str) -> List[Trade]:
        # Not used in streaming mode usually, but protocol demands it
        return []

    async def stream_trades(self) -> AsyncGenerator[Trade, None]:
        """
        Yields real-time trades from WS.
        """
        if not self._session:
            self._session = aiohttp.ClientSession()

        while True: # Reconnection loop
            try:
                logger.info(f"Connecting to WS: {self.WS_URL}")
                async with self._session.ws_connect(self.WS_URL) as ws:
                    self._ws = ws
                    logger.info("WS Connected.")
                    
                    if self.subscription_targets:
                        logger.info(f"Auto-subscribing to {len(self.subscription_targets)} assets...")
                        await self.subscribe(self.subscription_targets)
                    
                    async for msg in ws:
                        if msg.type == aiohttp.WSMsgType.TEXT:
                            data = json.loads(msg.data)
                            # Parse Message
                            # Expected format: array of updates? or single object?
                            # Usually CLOB sends array of Event objects
                            
                            # Example: [{"event_type": "last_trade_price", "asset_id": "...", "price": "...", "size": "..."}]
                            
                            updates = data if isinstance(data, list) else [data]
                            for update in updates:
                                event_type = update.get('event_type')
                                
                                # We care about trade execution (last_trade_price update often implies it)
                                # Or "trades" channel if we subscribed to it.
                                # "Market" channel sends "last_trade_price" and "last_trade_size" diffs.
                                
                                if event_type in ["last_trade_price", "last_trade_size"]:
                                    # This is a trade!
                                    # Note: CLOB WS often splits price and size updates into diff messages.
                                    # This makes reconstructing atomicity hard. 
                                    # MVP: If we see price, we assume size is incoming or just use what we have.
                                    # Better: Look for 'match' events if available.
                                    # 'Market' channel sends aggregated updates.
                                    
                                    asset_id = update.get('asset_id')
                                    price = float(update.get('price', 0))
                                    size = float(update.get('size', 0)) # This might be total volume or last size?
                                    # CLOB documentation says "last_trade_size".
                                    
                                    if not asset_id or (price == 0 and size == 0):
                                        continue
                                        
                                    market_id = self._asset_to_market_map.get(asset_id, 'UNKNOWN')
                                    
                                    t = Trade(
                                        id=f"live_{time.time_ns()}",
                                        market_id=market_id,
                                        timestamp=time.time() * 1000,
                                        maker_address="0x0000000000000000000000000000000000000000", # Hidden in public feed
                                        taker_address="0x0000000000000000000000000000000000000000",
                                        side="BUY", # We don't know side easily from just price update without context. Assume BUY or infer from price movement? MVP: "MATCH"
                                        price=price,
                                        size=size,
                                        value_usdc=price * size,
                                        asset_id=asset_id
                                    )
                                    yield t
                                    
                        elif msg.type == aiohttp.WSMsgType.ERROR:
                            logger.error("WS Error")
                            break
                            
            except Exception as e:
                logger.error(f"WS Connection Failed: {e}")
                await asyncio.sleep(5) # Backoff

    async def close(self):
        if self._ws:
            await self._ws.close()
        if self._session:
            await self._session.close()
