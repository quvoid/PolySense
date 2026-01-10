import aiohttp
import logging
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)

class SubgraphClient:
    """
    Client for interacting with Polymarket's GraphQL Subgraph (Goldsky).
    """
    # Goldsky Orderbook Subgraph for Polymarket
    SUBGRAPH_URL = "https://api.goldsky.com/api/public/project_cl6mb8i9h0003e201j6li0diw/subgraphs/orderbook-subgraph/0.0.1/gn"

    def __init__(self, session: Optional[aiohttp.ClientSession] = None):
        self._session = session
        self._own_session = False

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
            self._own_session = True
        return self._session

    async def close(self):
        if self._own_session and self._session and not self._session.closed:
            await self._session.close()

    async def query(self, query_str: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Executes a raw GraphQL query.
        """
        session = await self._get_session()
        payload = {"query": query_str}
        if variables:
            payload["variables"] = variables

        try:
            async with session.post(self.SUBGRAPH_URL, json=payload) as resp:
                if resp.status != 200:
                    logger.error(f"Subgraph query failed: {resp.status}")
                    logger.error(await resp.text())
                    return {}
                
                data = await resp.json()
                if "errors" in data:
                    logger.error(f"GraphQL Errors: {data['errors']}")
                    return {}
                
                return data.get("data", {})
        except Exception as e:
            logger.error(f"Error querying subgraph: {e}")
            return {}

    async def get_recent_fills(self, limit: int = 10) -> List[Dict]:
        """
        Fetches recent OrderFilledEvents.
        """
        query_str = """
        query GetFills($limit: Int!) {
            orderFilledEvents(first: $limit, orderBy: timestamp, orderDirection: desc) {
                id
                transactionHash
                timestamp
                maker
                taker
                makerAssetId
                takerAssetId
                makerAmountFilled
                takerAmountFilled
            }
        }
        """
        variables = {"limit": limit}
        
        data = await self.query(query_str, variables)
        return data.get("orderFilledEvents", [])

    async def get_asset_condition(self, asset_id: str) -> Optional[str]:
        """
        Resolves a Token ID (Asset ID) to its Condition ID using MarketData entity.
        """
        query_str = """
        query GetAsset($id: ID!) {
            marketData(id: $id) {
                condition
            }
        }
        """
        variables = {"id": asset_id}
        data = await self.query(query_str, variables)
        market_data = data.get("marketData")
        if market_data:
            return market_data.get("condition")
        return None
