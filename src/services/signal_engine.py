import logging
import uuid
from typing import List, Optional
from datetime import datetime
from src.models.types import Trade
from src.models.signals import Signal
from src.db.models import Wallet
from src.services.rules import BaseRule, FreshWhaleRule, HighSizeRule, SmartMoneyRule

logger = logging.getLogger(__name__)

class SignalEngine:
    """
    Orchestrates rule evaluation and signal generation.
    """
    def __init__(self):
        self.rules: List[BaseRule] = [
            FreshWhaleRule(),
            HighSizeRule(),
            SmartMoneyRule()
        ]
        # Simple in-memory stats (in production, fetch from DB/Cache)
        self.market_stats = {
            "avg_trade_size": 100.0 # seed value
        }

    async def process_trade(self, trade: Trade, wallet: Optional[Wallet]) -> Optional[Signal]:
        """
        Runs all rules on a trade and returns a Signal if score threshold met.
        """
        total_score = 0
        reasons = []
        
        # Update running stats (simplified)
        self._update_stats(trade)
        
        for rule in self.rules:
            try:
                score, reason = rule.evaluate(trade, wallet, self.market_stats)
                if score > 0 and reason:
                    total_score += score
                    reasons.append(reason)
            except Exception as e:
                logger.error(f"Rule {rule.name} failed: {e}")

        # Thresholds
        if total_score >= 30: # arbitrary threshold for MVP
            risk_level = "HIGH" if total_score >= 60 else "MEDIUM" if total_score >= 40 else "LOW"
            
            signal = Signal(
                id=str(uuid.uuid4()),
                trade_id=trade.id,
                timestamp=int(datetime.utcnow().timestamp() * 1000),
                type="ANOMALY_DETECTED",
                score=total_score,
                risk_level=risk_level,
                reasons=reasons,
                metadata={
                    "wallet": wallet.address if wallet else "unknown",
                    "market": trade.market_id
                }
            )
            logger.info(f"SIGNAL GENERATED: {signal}")
            return signal
        
        return None

    def _update_stats(self, trade: Trade):
        # Exponential moving average for trade size
        alpha = 0.1
        current = self.market_stats["avg_trade_size"]
        self.market_stats["avg_trade_size"] = (alpha * trade.size) + ((1 - alpha) * current)
