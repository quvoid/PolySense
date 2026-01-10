
import asyncio
import logging
import aiohttp
from src.clients.polymarket import PolymarketClient

# Setup logging
logging.basicConfig(level=logging.INFO)

async def main():
    client = PolymarketClient()
    
    print("Step 1: Loading ID from debug_trade.json...")
    import json
    try:
        with open("debug_trade.json", "r") as f:
            trade = json.load(f)
            raw_id = trade.get("conditionId") or trade.get("market")
            print(f"Loaded ID: {raw_id}")
    except FileNotFoundError:
        print("debug_trade.json not found. Run previous step first.")
        return

    print("-" * 20)
    print("Step 2: Resolving Metadata via Client...")
    title = await client.get_market_metadata(raw_id)
    print(f"Resolved Title: {title}")
    
    if title:
        print("SUCCESS: Resolved to a human-readable title.")
    else:
        print("FAILURE: Could not resolve title.")
    
    await client.close()

    await client.close()

if __name__ == "__main__":
    asyncio.run(main())
