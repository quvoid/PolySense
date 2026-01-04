import aiohttp
import asyncio
import sys
import socket

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# Gamma API for markets is usually reliable
MARKETS_URL = "https://gamma-api.polymarket.com/markets?limit=1&active=true"

async def main():
    connector = aiohttp.TCPConnector(family=socket.AF_INET, ssl=False)
    async with aiohttp.ClientSession(connector=connector) as session:
        # 1. Get a Market ID
        print("Fetching a market...")
        market_id = None
        async with session.get(MARKETS_URL) as resp:
            if resp.status == 200:
                data = await resp.json()
                if data and isinstance(data, list):
                    market = data[0]
                    market_id = market.get("conditionId") or market.get("id")
                    print(f"Found Market ID: {market_id}")
            else:
                print(f"Failed to fetch markets: {resp.status}")

        if not market_id:
            print("Cannot proceed without market ID.")
            return

        # 2. Get Trades for this market
        ui_trades_url = f"https://data-api.polymarket.com/trades?market={market_id}&limit=1"
        print(f"Fetching trades from: {ui_trades_url}")
        
        async with session.get(ui_trades_url) as resp:
            print(f"Status: {resp.status}")
            if resp.status == 200:
                data = await resp.json()
                if data and isinstance(data, list) and len(data) > 0:
                    print("---TRADE KEYS (Filtered)---")
                    for k in sorted(data[0].keys()):
                        print(k)
                    print("---END KEYS---")
                else:
                    print(f"No trades or invalid data: {data}")
            else:
                print("Failed.")

if __name__ == "__main__":
    asyncio.run(main())
