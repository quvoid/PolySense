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
                        ofType {
                            name
                            kind
                        }
                    }
                }
            }
        }
        """
        async with session.post(URL, json={"query": query}) as resp:
            data = await resp.json()
            fields = data.get("data", {}).get("__type", {}).get("fields", [])
            with open("debug_market_fields.txt", "w") as f:
                json.dump(fields, f, indent=2)
            print("Done writing MarketData fields.")
            
        # Also let's try to query one MarketData item to see what it looks like
        query_val = """
        {
            marketDatas(first: 1) {
                id
                marketSlug
                question
                outcome0
                outcome1
            }
        }
        """
        # Note: I'm guessing field names like 'marketSlug', 'question' based on common Polymarket schemas. 
        # The file output will confirm the real names.

if __name__ == "__main__":
    if asyncio.get_event_loop_policy().__class__.__name__ == 'WindowsProactorEventLoopPolicy':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
