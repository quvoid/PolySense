import requests
import json

def get_valid_asset_id():
    # Fetch active markets from CLOB API
    url = "https://clob.polymarket.com/sampling-simplified-markets"
    try:
        response = requests.get(url)
        data = response.json()
        
        # 'data' is likely a list of markets or dict with 'data' key
        markets = data.get('data', []) if isinstance(data, dict) else data
        
        if markets:
            # Inspect first market
            m = markets[0]
            if 'tokens' in m and isinstance(m['tokens'], list):
                # tokens is usually list of {token_id: "...", outcome: "..."}
                first_token = m['tokens'][0]
                asset_id = first_token.get('token_id')
                
            if asset_id:
                print(f"ASSET_ID_START")
                print(f"{asset_id}")
                print(f"ASSET_ID_END")
            else:
                print("No asset_id found in first market object keys:", m.keys())
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    get_valid_asset_id()
