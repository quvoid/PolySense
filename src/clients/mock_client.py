import asyncio
import random
import logging
from datetime import datetime
from typing import List
from src.models.types import Trade

logger = logging.getLogger(__name__)

class MockPolymarketClient:
    """
    Generates realistic fake trade data for development/testing
    when API access is restricted or keys are missing.
    """
    def __init__(self):
        self.markets = ["0xMOCK_TRUMP_YES", "0xMOCK_BIDEN_NO", "0xMOCK_ETH_UP"]
        self.sides = ["BUY", "SELL"]
        self.assets = ["2145", "9821"]
        logger.info("Initialized Mock Polymarket Client")

    async def get_recent_trades(self, limit: int = 10) -> List[Trade]:
        """
        Simulates fetching recent trades.
        """
        # Simulate network latency
        await asyncio.sleep(0.5)
        
        trades = []
        num_trades = random.randint(0, limit)
        
        for _ in range(num_trades):
            # Generate random realistic trade
            price = random.uniform(0.30, 0.70)
            
            # 10% Chance of HUGE WHALE TRADE to trigger signal
            if random.random() < 0.1:
                size = random.uniform(10000, 50000)
                logger.debug("Generating WHALE trade...")
            else:
                size = random.uniform(10, 500)
                
            side = random.choice(self.sides)
            
            t = Trade(
                id=f"mock_{int(datetime.now().timestamp() * 1000)}_{random.randint(1000,9999)}",
                market_id=random.choice(self.markets),
                timestamp=int(datetime.now().timestamp() * 1000),
                maker_address=f"0x{random.randint(0, 2**160):040x}",
                taker_address=f"0x{random.randint(0, 2**160):040x}",
                side=side,
                price=price,
                size=size,
                value_usdc=price * size,
                asset_id=random.choice(self.assets)
            )
            trades.append(t)
            
        logger.debug(f"Generated {len(trades)} mock trades")
        return trades

    async def get_active_markets(self):
        return [] # Not used heavily yet

    async def close(self):
        logger.info("Mock Client closed")
