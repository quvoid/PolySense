import asyncio
import logging
from src.clients.polymarket import PolymarketClient
from src.services.alerts import DiscordAlertService
from src.models.signals import Signal
from src.models.types import Trade

# Configure logging
logging.basicConfig(level=logging.INFO)

async def test_gamma_fetch():
    client = PolymarketClient()
    # Use the conditionId from debug_trade.json
    condition_id = "0xc658024ec8d7a66d021488e82264fe04d8b78019bca70d422c98c7fe48e4e15a"
    print(f"Fetching market for condition_id: {condition_id}")
    market = await client.get_market(condition_id)
    if market:
        print(f"SUCCESS: Found market.")
        print(f"Slug: {market.slug}")
        print(f"Question: {market.question}")
    else:
        print("FAILURE: Market not found via API (might be expired or network issue).")
    await client.close()

async def test_alert_url_generation():
    service = DiscordAlertService("dummy_url")
    
    # Mock data
    signal = Signal(
        id="sig1",
        trade_id="1",
        timestamp=123456789,
        type="WHALE_BUY", 
        risk_level="HIGH", 
        score=90, 
        reasons=["Big buy"]
    )
    trade = Trade(
        id="1", market_id="0x123", timestamp=123456, maker_address="0xABC", 
        taker_address="0xDEF", side="BUY", price=0.5, size=100, value_usdc=50
    )
    market_slug = "test-market-slug-2024"
    
    # Test with slug
    embed = service._build_embed(signal, trade, None, market_slug)
    description = embed['description']
    expected_url = f"https://polymarket.com/event/{market_slug}"
    
    if expected_url in description:
        print(f"SUCCESS: Alert description contains correct URL: {expected_url}")
    else:
        print(f"FAILURE: Alert description missing URL. Content:\n{description}")

async def main():
    print("--- Testing API Fetch ---")
    await test_gamma_fetch()
    print("\n--- Testing Alert Construction ---")
    await test_alert_url_generation()

if __name__ == "__main__":
    asyncio.run(main())
