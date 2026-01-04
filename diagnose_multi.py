import aiohttp
import asyncio
import sys
import socket

# Force IPv4
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

URLS = [
    "https://clob.polymarket.com/trades?limit=5",
    "https://clob.polymarket.com/data/trades?limit=5",
    "https://gamma-api.polymarket.com/query?query={trader{id}}", # unlikely
    "https://data-api.polymarket.com/activity?limit=5"
]

async def test(session, url):
    print(f"Testing {url}...")
    try:
        async with session.get(url, timeout=5) as resp:
            print(f"[{resp.status}] {url}")
            if resp.status == 200:
                try:
                    data = await resp.json()
                    # Check if list and has price
                    if isinstance(data, list) and len(data) > 0:
                        first = data[0]
                        print(f"  Keys: {list(first.keys())}")
                    elif isinstance(data, dict):
                         print(f"  Keys: {list(data.keys())}")
                    else:
                        print(f"  Type: {type(data)}")
                except:
                    print("  Not JSON")
    except Exception as e:
        print(f"Failed: {e}")

async def main():
    connector = aiohttp.TCPConnector(family=socket.AF_INET, ssl=False)
    async with aiohttp.ClientSession(connector=connector) as session:
        for url in URLS:
            await test(session, url)

if __name__ == "__main__":
    asyncio.run(main())
