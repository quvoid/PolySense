import aiohttp
import asyncio
import sys
import json
import socket

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# 1. Get a Market ID
MARKETS_URL = "https://gamma-api.polymarket.com/markets?limit=1&active=true&closed=false"
WS_URL = "wss://ws-live-data.polymarket.com/ws/market" # Based on docs, usually /ws/market or similar

async def main():
    connector = aiohttp.TCPConnector(family=socket.AF_INET, ssl=False)
    async with aiohttp.ClientSession(connector=connector) as session:
        # Fetch generic market
        print("Fetching active market...")
        market_id = None
        async with session.get(MARKETS_URL) as resp:
            data = await resp.json()
            if data:
                # Gamma API structure usually has 'id' or 'conditionId'
                # let's try finding a valid asset ID
                m = data[0]
                market_id = m.get("id")
                print(f"Market ID: {market_id} | Slug: {m.get('slug')}")
        
        if not market_id:
            print("No market found.")
            return

        # Attempt WS connection
        # Documentation implies we might need to subscribe
        # Common pattern: {"assets": [asset_id], "type": "market"}
        
        print(f"Connecting to {WS_URL}...")
        try:
            async with session.ws_connect("wss://ws-live-data.polymarket.com/ws/market") as ws:
                print("Connected! Sending sub...")
                
                # Payload based on general CLOB/Gamma patterns
                # Try simple asset sub
                sub_msg = {
                    "assets": [market_id],
                    "type": "market"
                }
                await ws.send_json(sub_msg)
                
                print("Listening for 5 seconds...")
                async for msg in ws:
                    if msg.type == aiohttp.WSMsgType.TEXT:
                        print(f"Received: {msg.data[:200]}")
                        # If we get ANY data, it's a success
                        break
                    elif msg.type == aiohttp.WSMsgType.ERROR:
                        print(f"Error: {msg.data}")
                        break
            
        except Exception as e:
            print(f"WS Failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
