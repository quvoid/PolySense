import asyncio
import aiohttp
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("WS_Test")

async def test_ws():
    url = "wss://ws-subscriptions-clob.polymarket.com/ws/market" 
    # Note: URL structure guess based on screenshot (usually /ws/market or similar). 
    # Screenshot just says wss://...clob.polymarket.com without path.
    # Standard CLOB WS often allows connection to root or specific path.
    # Let's try base first, if fails try /ws/market
    
    urls_to_try = [
        "wss://ws-subscriptions-clob.polymarket.com/ws/market",
        "wss://ws-subscriptions-clob.polymarket.com"
    ]

    for uri in urls_to_try:
        logger.info(f"Connecting to {uri}...")
        try:
            async with aiohttp.ClientSession() as session:
                async with session.ws_connect(uri) as ws:
                    logger.info("Connected! Sending subscription...")
                    
                    # Try to subscribe to a known active market (we need a market ID).
                    # We can use the Gamma API to get a market ID, or just try a wildcard/popular structure if known.
                    # Without a specific market ID, we might just look for heartbeat.
                    
                    # Common CLOB subscription format
                    sub_msg = {
                        "type": "Market",
                        "assets_ids": ["1000747703786340566015724856532527028503636764599967719904399989989293515601975"],
                        "action": "subscribe"
                    }
                    # Or maybe generic "trades"
                    
                    # Just wait for welcome message first
                    msg = await ws.receive_str()
                    logger.info(f"Received: {msg}")
                    
                    await ws.send_json(sub_msg)
                    logger.info(f"Sent: {sub_msg}")
                    
                    async for msg in ws:
                        logger.info(f"Stream: {msg.data}")
                        if msg.type == aiohttp.WSMsgType.TEXT:
                            pass
                        elif msg.type == aiohttp.WSMsgType.ERROR:
                            break
                        
                        # Stop after a few messages
                        await asyncio.sleep(1)
                        break
            return # Success if we got here
        except Exception as e:
            logger.error(f"Failed {uri}: {e}")

if __name__ == "__main__":
    asyncio.run(test_ws())
