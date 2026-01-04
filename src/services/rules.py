from abc import ABC, abstractmethod
from typing import Optional, Tuple
from datetime import datetime, timedelta
from src.models.types import Trade
from src.db.models import Wallet

class BaseRule(ABC):
    """
    Abstract base class for signal detection rules.
    """
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def evaluate(self, trade: Trade, wallet: Optional[Wallet], market_stats: dict) -> Tuple[int, Optional[str]]:
        """
        Returns:
            score (int): Contribution to signal confidence (0-100)
            reason (str | None): Human-readable explanation if rule triggered
        """
        pass

class FreshWhaleRule(BaseRule):
    """
    Detects large trades from wallets created very recently (<24h).
    """
    name = "FRESH_WHALE"
    
    def evaluate(self, trade: Trade, wallet: Optional[Wallet], market_stats: dict) -> Tuple[int, Optional[str]]:
        if not wallet:
            return 0, None
            
        is_large = trade.value_usdc > 1000 # Configurable threshold
        
        # Check wallet age
        # Note: wallet.first_seen is datetime
        age = datetime.utcnow() - wallet.first_seen
        is_fresh = age < timedelta(hours=24)
        
        if is_large and is_fresh:
            return 40, f"Fresh Wallet (Age {age.seconds//3600}h) executing large trade (${trade.value_usdc:.0f})"
        
        return 0, None

class HighSizeRule(BaseRule):
    """
    Detects trades significantly larger than the market average.
    """
    name = "HIGH_SIZE"
    
    def evaluate(self, trade: Trade, wallet: Optional[Wallet], market_stats: dict) -> Tuple[int, Optional[str]]:
        avg_size = market_stats.get("avg_trade_size", 0)
        if avg_size == 0 or trade.size < 10: 
            return 0, None
            
        ratio = trade.size / avg_size
        
        if ratio > 5.0:
            return 30, f"Huge Trade Size ({ratio:.1f}x Market Avg)"
        elif ratio > 3.0:
            return 15, f"Large Trade Size ({ratio:.1f}x Market Avg)"
            
        return 0, None

class SmartMoneyRule(BaseRule):
    """
    Detects activity from profitable wallets or high win-rate traders.
    """
    name = "SMART_MONEY"
    
    def evaluate(self, trade: Trade, wallet: Optional[Wallet], market_stats: dict) -> Tuple[int, Optional[str]]:
        if not wallet:
            return 0, None
            
        # Win rate check (mocked for now as 0 until we have resolution data)
        # But we can check profit
        if wallet.profit_usdc > 5000:
            return 25, f"Profitable Trader (Net Profit: ${wallet.profit_usdc:.0f})"
            
        return 0, None
