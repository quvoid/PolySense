import asyncio
import aiohttp
import json

ID = "0x6437a998611a0805c015e88dc057a9eb331b9c337d93ea175de5bc83387520f7"
URL = "https://gamma-api.polymarket.com/markets"

async def main():
    async with aiohttp.ClientSession() as session:
        # 1. Gamma Path Param
        url1 = f"https://gamma-api.polymarket.com/markets/{ID}"
        print(f"Trying {url1}...")
        async with session.get(url1) as resp:
            print(f"Gamma Path Status: {resp.status}")
            if resp.status == 200:
                print(await resp.text())
        
        # 2. CLOB Path Param
        url2 = f"https://clob.polymarket.com/markets/{ID}"
        print(f"Trying {url2}...")
        async with session.get(url2) as resp:
             print(f"CLOB Path Status: {resp.status}")
             if resp.status == 200:
                print(await resp.text())
             elif resp.status == 404:
                 # Try /markets with param?
                 url3 = "https://clob.polymarket.com/markets"
                 params = {"condition_id": ID}
                 async with session.get(url3, params=params) as resp3:
                     print(f"CLOB Query Status: {resp3.status}")
                     if resp3.status == 200:
                         print(await resp3.text())

if __name__ == "__main__":
    if asyncio.get_event_loop_policy().__class__.__name__ == 'WindowsProactorEventLoopPolicy':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
