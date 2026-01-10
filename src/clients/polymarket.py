import aiohttp
import asyncio
import logging
from typing import List, Optional
from src.models.types import Trade, Market

logger = logging.getLogger(__name__)

class PolymarketClient:
    """
    Async client for interacting with Polymarket Public APIs (Gamma and Data).
    Handles session management, error logging, and data parsing.
    """
    GAMMA_URL = "https://gamma-api.polymarket.com"
    CLOB_URL = "https://clob.polymarket.com"
    DATA_URL = "https://data-api.polymarket.com"

    def __init__(self, session: Optional[aiohttp.ClientSession] = None):
        self._session = session
        self._own_session = False

    async def _get_session(self) -> aiohttp.ClientSession:
        """
        Returns the active session or creates a new one if it doesn't exist.
        """
        if self._session is None or self._session.closed:
            import socket
            # Force IPv4 to avoid Windows semaphore timeouts and DNS delays
            connector = aiohttp.TCPConnector(family=socket.AF_INET, ssl=False)
            
            headers = {
                "User-Agent": "PolySense/1.0 (Educational; +http://github.com/example/polysense)",
                "Accept": "application/json"
            }
            
            timeout = aiohttp.ClientTimeout(total=30)
            self._session = aiohttp.ClientSession(
                connector=connector, 
                headers=headers, 
                timeout=timeout
            )
            self._own_session = True
        return self._session

    async def close(self):
        """
        Closes the session if it was created by this client.
        """
        if self._own_session and self._session and not self._session.closed:
            await self._session.close()

    async def get_recent_trades(self, limit: int = 100) -> List[Trade]:
        """
        Fetches recent global trades via the Data API.
        Returns a list of Trade objects.
        Handles errors gracefully by returning an empty list.
        """
        session = await self._get_session()
        url = f"{self.DATA_URL}/trades"
        params = {"limit": limit}
        
        try:
            async with session.get(url, params=params) as resp:
                resp.raise_for_status() # Check for 4xx/5xx
                
                try:
                    data = await resp.json()
                except Exception as json_err:
                    text = await resp.text()
                    logger.error(f"Failed to parse JSON. Status: {resp.status}. Content: {text[:200]}...")
                    return []

                if not data:
                    logger.warning(f"API returned empty data (Status: {resp.status})")
                
                trades = []
                for t in data:
                    try:
                        trade = Trade(
                            id=t.get("id", str(t.get("timestamp"))),
                            market_id=t.get("market") or t.get("conditionId"),
                            timestamp=t.get("timestamp"),
                            maker_address=t.get("maker"),
                            taker_address=t.get("taker"),
                            side=t.get("side"),
                            price=float(t.get("price")),
                            size=float(t.get("size")),
                            value_usdc=float(t.get("price")) * float(t.get("size")),
                            asset_id=t.get("asset"),
                            slug=t.get("slug")
                        )
                        trades.append(trade)
                    except Exception as e:
                        # Log but continue; don't break the whole batch for one bad record
                        # logger.debug(f"Skipping malformed trade: {e} | Data: {t}")
                        continue
                
                if not trades and data:
                    logger.warning(f"Parsed 0 trades from data. Type: {type(data)}. Content: {str(data)[:500]}")
                    
                return trades
        except aiohttp.ClientError as e:
            logger.error(f"Network error fetching trades: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error in get_recent_trades: {e}")
            return []

    async def get_market(self, market_id: str) -> Optional[Market]:
        """
        Fetches market details from CLOB API by condition_id.
        Returns a Market object if found, else None.
        """
        if not market_id:
            return None

        session = await self._get_session()
        # Gamma API failed (422/404), CLOB API works with path param
        url = f"{self.CLOB_URL}/markets/{market_id}"
        
        try:
            async with session.get(url) as resp:
                if resp.status == 200:
                    m = await resp.json()
                    # Response is a single market object
                    try:
                        # Ensure we get the condition_id (handle camelCase if needed)
                        cid = m.get("condition_id") or m.get("conditionId")
                        return Market(
                            id=str(m.get("id")),
                            condition_id=cid,
                            slug=m.get("slug") or "",
                            question=m.get("question") or "Unknown Question",
                            end_date=m.get("end_date"),
                            is_active=m.get("active", True),
                            outcomes=eval(m.get("outcomes", "[]")) if isinstance(m.get("outcomes"), str) else m.get("outcomes", []),
                            outcome_ids=eval(m.get("outcomePrices", "[]")) if isinstance(m.get("outcomePrices"), str) else []
                        )
                    except Exception as e:
                        logger.error(f"Failed to parse Market model: {e}")
                        return None
                elif resp.status == 404:
                     logger.warning(f"Market {market_id} not found in Gamma API.")
                     return None
                else:
                    logger.error(f"Gamma API returned {resp.status} for market {market_id}")
                    return None
        except Exception as e:
            logger.error(f"Error fetching market {market_id}: {e}")
            return None

    async def get_market_metadata(self, market_id: str) -> Optional[str]:
        """
        Resolves a Market ID (Condition ID or Token ID) to a human-readable question title.
        Uses the Gamma API.
        """
        market = await self.get_market(market_id)
        if market:
            return market.question
        return None

