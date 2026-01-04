import aiohttp
import asyncio
import sys
import socket
import json

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

URL = "https://clob.polymarket.com/data/trades?limit=5"

async def main():
    connector = aiohttp.TCPConnector(family=socket.AF_INET, ssl=False)
    async with aiohttp.ClientSession(connector=connector) as session:
        print(f"Fetching {URL}...")
        async with session.get(URL) as resp:
            print(f"Status: {resp.status}")
            if resp.status == 200:
                try:
                    data = await resp.json()
                    if isinstance(data, list) and len(data) > 0:
                        print("Success! Data found.")
                        print(json.dumps(data[0], indent=2))
                    else:
                        print(f"Empty/Invalid: {data}")
                except Exception as e:
                    print(f"Parse Error: {e}")
            else:
                text = await resp.text()
                print(f"Failed. Body: {text[:200]}")

if __name__ == "__main__":
    asyncio.run(main())
