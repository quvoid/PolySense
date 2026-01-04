from datetime import datetime
from typing import List, Dict, Optional
from pydantic import BaseModel, Field

class Signal(BaseModel):
    """
    Represents a detected market anomaly or interesting event.
    """
    id: str
    trade_id: str
    timestamp: int  # Unix timestamp (ms)
    type: str = Field(..., description="e.g. WHALE_ENTRY, FRESH_WALLET")
    score: int = Field(..., ge=0, le=100)
    risk_level: str = Field(..., description="LOW, MEDIUM, HIGH")
    reasons: List[str]
    metadata: Dict = Field(default_factory=dict)
    
    def __str__(self):
        return f"[{self.risk_level}] {self.type} (Score: {self.score}): {', '.join(self.reasons)}"
