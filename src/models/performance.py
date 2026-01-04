from pydantic import BaseModel
from typing import List, Optional
from datetime import date

class DailyPerformance(BaseModel):
    date: date
    total_pnl: float
    trade_count: int
    active_wallets: int

class WalletROI(BaseModel):
    address: str
    total_volume: float
    total_profit: float
    roi_percent: float
    win_rate: float
