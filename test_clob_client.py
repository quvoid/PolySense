import asyncio
import os
import sys

# Ensure Windows loop compatibility if using async (though py-clob-client is sync/async, we check basic usage)
if sys.platform == 'win32':
    import asyncio
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from py_clob_client.client import ClobClient
from py_clob_client.clob_types import ApiCreds

# Top market ID from previous test
MARKET_ID = "0xdf96705489ce99a6f6ba35b8796e633fce0702f9bcad72b116ac6361dd24780e"

def main():
    print("Initializing ClobClient (No Keys)...")
    # Initializing without keys? The library might allow it for read-only.
    # Pass dummy chain_id (we are just reading)
    try:
        client = ClobClient("https://clob.polymarket.com") 
        print("Client initialized.")
        
        print(f"Fetching trades for market {MARKET_ID}...")
        try:
            # Usually get_trades takes market_id or params in a specific way
            # Checking hypothetical signature or common usage
            trades = client.get_trades(market=MARKET_ID)
            print(f"Success? Type: {type(trades)}")
            if trades:
                print(trades[0])
            else:
                print("Empty trades list.")
        except Exception as e:
            print(f"Fetch Failed: {e}")
            
    except Exception as e:
        print(f"Init Failed: {e}")

if __name__ == "__main__":
    main()
