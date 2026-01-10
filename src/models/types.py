from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

class Market(BaseModel):
    """
    Represents a single prediction market contract.
    """
    id: str = Field(..., description="Internal ID used by Gamma API")
    condition_id: str = Field(..., description="The unique identifier for matching trades")
    slug: str = Field(..., description="URL slug for the market")
    question: str
    end_date: Optional[datetime] = None
    is_active: bool = True
    outcomes: List[str] = Field(default_factory=list, description="Possible outcomes, e.g. ['Yes', 'No']")
    outcome_ids: List[str] = Field(default_factory=list, description="CLOB Token IDs for the outcomes")
    
class Trade(BaseModel):
    """
    Represents a trade executed on the order book.
    """
    id: str
    market_id: str = Field(..., description="The condition_id of the market")
    timestamp: datetime
    maker_address: str
    taker_address: str
    side: str = Field(..., description="BUY or SELL")
    price: float
    size: float
    value_usdc: float
    asset_id: Optional[str] = None
    slug: Optional[str] = None
    
    # Analysis fields
    is_large_trade: bool = False

class WalletProfile(BaseModel):
    """
    Tracks the behavior of a single wallet address.
    """
    address: str
    first_seen: datetime
    last_active: datetime
    total_trades: int = 0
    total_volume_usdc: float = 0.0
    
    # Intelligence fields
    risk_score: float = 0.0
    labels: List[str] = Field(default_factory=list)
