import asyncio
from src.services.alerts import DiscordAlertService
from src.models.signals import Signal
from src.models.types import Trade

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
        id="1", market_id="0x123", timestamp=1767596425, maker_address="0xABC", 
        taker_address="0xDEF", side="BUY", price=0.5, size=100, value_usdc=50
    )
    market_slug = "btc-updown-15m-1767596400"
    
    # Test with slug
    print(f"Testing with slug: {market_slug}")
    embed = service._build_embed(signal, trade, None, market_slug)
    description = embed['description']
    expected_url = f"https://polymarket.com/event/{market_slug}"
    
    if expected_url in description:
        print(f"SUCCESS: Alert description contains correct URL: {expected_url}")
    else:
        print(f"FAILURE: Alert description missing URL. Content:\n{description}")

    # Test without slug (fallback)
    print("\nTesting fallback (no slug):")
    embed_fallback = service._build_embed(signal, trade, None, None)
    expected_fallback = f"https://polymarket.com/event/{trade.market_id}"
    if expected_fallback in embed_fallback['description']:
        print(f"SUCCESS: Fallback URL correct: {expected_fallback}")
    else:
         print(f"FAILURE: Fallback URL incorrect.\n{embed_fallback['description']}")

if __name__ == "__main__":
    asyncio.run(test_alert_url_generation())
