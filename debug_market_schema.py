import asyncio
import aiohttp
import json

URL = "https://api.goldsky.com/api/public/project_cl6mb8i9h0003e201j6li0diw/subgraphs/orderbook-subgraph/0.0.1/gn"

async def main():
    async with aiohttp.ClientSession() as session:
        query = """
        {
            __type(name: "MarketData") {
                fields {
                    name
                    type {
                        name
                        kind
                    }
                }
            }
        }
        """
        async with session.post(URL, json={"query": query}) as resp:
            data = await resp.json()
            fields = data.get("data", {}).get("__type", {}).get("fields", [])
            # Simplified print
            for f in fields:
                print(f"Field: {f['name']} | Type: {f['type']['name'] if f['type']['name'] else f['type']['kind']}")

if __name__ == "__main__":
    if asyncio.get_event_loop_policy().__class__.__name__ == 'WindowsProactorEventLoopPolicy':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
