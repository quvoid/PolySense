from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class BacktestTrade(BaseModel):
    """
    Represents a hypothetical trade executed during backtesting.
    """
    signal_id: str
    market_id: str
    entry_price: float
    size: float
    entry_time: datetime
    exit_price: Optional[float] = None
    exit_time: Optional[datetime] = None
    pnl: float = 0.0
    status: str = "OPEN" # OPEN, CLOSED
