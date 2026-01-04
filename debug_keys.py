import aiohttp
import asyncio
import sys
import socket

# Force IPv4
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

URL = "https://data-api.polymarket.com/trades?limit=1"

async def main():
    connector = aiohttp.TCPConnector(family=socket.AF_INET, ssl=False)
    async with aiohttp.ClientSession(connector=connector) as session:
        async with session.get(URL) as resp:
            try:
                data = await resp.json()
                if data and isinstance(data, list):
                    import json
                    print("---FIRST ITEM---")
                    print(json.dumps(data[0], indent=2))
                    print("---END ITEM---")
                else:
                    print(f"DATA NOT LIST: {type(data)} {data}")
            except Exception as e:
                print(f"ERROR: {e}")

if __name__ == "__main__":
    asyncio.run(main())
