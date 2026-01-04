import aiohttp
import asyncio
import sys
import socket
import json

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# Market ID for "Will Trump win?" or similar high volume
MARKET_ID = "0xdf96705489ce99a6f6ba35b8796e633fce0702f9bcad72b116ac6361dd24780e"

URL = f"https://clob.polymarket.com/data/trades?market={MARKET_ID}&limit=5"

async def main():
    connector = aiohttp.TCPConnector(family=socket.AF_INET, ssl=False)
    # CLOB often needs User-Agent
    headers = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
    
    async with aiohttp.ClientSession(connector=connector, headers=headers) as session:
        print(f"Fetching {URL}...")
        async with session.get(URL) as resp:
            print(f"Status: {resp.status}")
            if resp.status == 200:
                try:
                    data = await resp.json()
                    if isinstance(data, list) and len(data) > 0:
                        first = data[0]
                        print("Match found!")
                        print(json.dumps(first, indent=2))
                    else:
                        print(f"Empty or invalid data: {data}")
                except Exception as e:
                    text = await resp.text()
                    print(f"Error parsing: {e} | Body: {text[:200]}")
            else:
                text = await resp.text()
                print(f"Failed. Body: {text[:200]}")

if __name__ == "__main__":
    asyncio.run(main())
