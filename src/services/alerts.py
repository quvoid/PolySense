import aiohttp
import logging
import time
from typing import Optional
from src.models.signals import Signal
from src.models.types import Trade
from src.db.models import Wallet

logger = logging.getLogger(__name__)

class DiscordAlertService:
    """
    Sends rich alerts to Discord via Webhooks.
    """
    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url
        self._last_alert_time = 0
        self._min_interval = 2.0 # Max 1 alert per 2 seconds

    async def send_alert(self, signal: Signal, trade: Trade, wallet: Optional[Wallet] = None, market_slug: Optional[str] = None):
        """
        Formats and sends a signal alert to Discord.
        """
        if not self.webhook_url:
            return

        # Rate Limit
        now = time.time()
        if now - self._last_alert_time < self._min_interval:
            logger.warning("Alert rate limited.")
            return
        
        self._last_alert_time = now

        try:
            embed = self._build_embed(signal, trade, wallet, market_slug)
            payload = {
                "username": "PolySense Bot",
                "avatar_url": "https://i.imgur.com/4M34hi2.png",
                "embeds": [embed]
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(self.webhook_url, json=payload) as resp:
                    if resp.status not in [200, 204]:
                        logger.error(f"Failed to send Discord alert: {resp.status} {await resp.text()}")
                    else:
                        logger.info(f"Discord alert sent for {signal.type}")
                        
        except Exception as e:
            logger.error(f"Error sending Discord alert: {e}")

    def _build_embed(self, signal: Signal, trade: Trade, wallet: Optional[Wallet], market_slug: Optional[str]) -> dict:
        """
        Constructs the Discord Embed object.
        """
        # Color mapping
        colors = {
            "HIGH": 0xFF0000,   # Red
            "MEDIUM": 0xFFA500, # Orange
            "LOW": 0x00FF00     # Green
        }
        color = colors.get(signal.risk_level, 0x808080)

        # Market Link
        if market_slug:
             market_url = f"https://polymarket.com/event/{market_slug}"
        else:
             # Fallback: Don't use ID if it looks like a hash (starts with 0x or plain number) as it causes 404s.
             # Better to link to home or search.
             market_url = f"https://polymarket.com/?q={trade.market_id}" 
        
        # Wallet Info
        wallet_link = f"https://polymarket.com/profile/{trade.maker_address}"
        wallet_stats = ""
        if wallet:
            wallet_stats = f"\n💰 **Profit:** ${wallet.profit_usdc:.0f}\n📊 **Win Rate:** {wallet.win_rate*100:.1f}%"

        description = (
            f"**Event**: {trade.side} **${trade.value_usdc:.0f}** on <{market_url}>\n"
            f"**Price**: {trade.price:.3f} | **Size**: {trade.size:.2f}\n"
            f"**Wallet**: [`{trade.maker_address[:6]}...`]({wallet_link}){wallet_stats}\n\n"
            f"**Reasons**:\n" + "\n".join([f"• {r}" for r in signal.reasons])
        )

        return {
            "title": f"🚨 {signal.type.replace('_', ' ')} DETECTED",
            "description": description,
            "color": color,
            "footer": {
                "text": f"PolySense • Score: {signal.score}/100"
            },
            "timestamp": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(signal.timestamp/1000))
        }
