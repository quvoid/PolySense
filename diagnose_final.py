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
    headers = {"User-Agent": "Mozilla/5.0"}
    
    async with aiohttp.ClientSession(connector=connector, headers=headers) as session:
        print(f"Fetching {URL}...")
        async with session.get(URL) as resp:
            print(f"Status: {resp.status}")
            try:
                data = await resp.json()
                print(f"Data Type: {type(data)}")
                print(f"Data Content: {data}")
            except Exception as e:
                print(f"Failed to parse JSON: {e}")
                text = await resp.text()
                print(f"Raw Text: {text[:500]}")

if __name__ == "__main__":
    asyncio.run(main())
