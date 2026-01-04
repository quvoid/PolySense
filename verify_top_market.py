import aiohttp
import asyncio
import sys
import socket
import json

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# Get Top Volume Market
MARKETS_URL = "https://gamma-api.polymarket.com/markets?limit=1&active=true&closed=false&order=volume24hr&ascending=false"

async def main():
    connector = aiohttp.TCPConnector(family=socket.AF_INET, ssl=False)
    async with aiohttp.ClientSession(connector=connector) as session:
        # 1. Get Top Market
        print("Fetching Top Volume Market...")
        market_id = None
        async with session.get(MARKETS_URL) as resp:
            data = await resp.json()
            if data and isinstance(data, list):
                m = data[0]
                market_id = m.get("conditionId") or m.get("id")
                print(f"Top Market: {m.get('question')} (ID: {market_id})")
                print(f"Volume: {m.get('volume24hr')}")
        
        if not market_id:
            print("No market found.")
            return

        # 2. Get Trades
        trades_url = f"https://data-api.polymarket.com/trades?market={market_id}&limit=5"
        print(f"Fetching trades: {trades_url}")
        
        async with session.get(trades_url) as resp:
            print(f"Status: {resp.status}")
            if resp.status == 200:
                data = await resp.json()
                if data and isinstance(data, list) and len(data) > 0:
                    print("---TRADE KEYS (Success?)---")
                    first = data[0]
                    # Check for critical price fields
                    if "price" in first and "size" in first:
                        print("SUCCESS! Found price/size data.")
                        print(json.dumps(first, indent=2))
                    else:
                        print("FAILED. No price/size data.")
                        print(json.dumps(first, indent=2))
                else:
                    print(f"No trades returned: {data}")

if __name__ == "__main__":
    asyncio.run(main())
