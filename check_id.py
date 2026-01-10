
import asyncio
import aiohttp
import json

async def check():
    url = "https://data-api.polymarket.com/trades?limit=1"
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            data = await resp.json()
            if data:
                print(json.dumps(data[0], indent=2))
            else:
                print("No data found")

if __name__ == "__main__":
    asyncio.run(check())
