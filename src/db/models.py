from datetime import datetime
from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from src.db.base import Base

class Market(Base):
    __tablename__ = "markets"

    id = Column(String, primary_key=True)  # conditionId or marketId
    question = Column(String)
    url = Column(String)
    active = Column(Boolean, default=True)

    trades = relationship("Trade", back_populates="market")

class Wallet(Base):
    __tablename__ = "wallets"

    address = Column(String, primary_key=True)
    first_seen = Column(DateTime, default=datetime.utcnow)
    last_active = Column(DateTime, default=datetime.utcnow)
    total_trades = Column(Integer, default=0)
    total_volume_usdc = Column(Float, default=0.0)
    risk_score = Column(Float, default=0.0)
    profit_usdc = Column(Float, default=0.0)
    win_rate = Column(Float, default=0.0)

    positions = relationship("Position", back_populates="wallet")

class Position(Base):
    __tablename__ = "positions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    wallet_address = Column(String, ForeignKey("wallets.address"), nullable=False)
    market_id = Column(String, ForeignKey("markets.id"), nullable=False)
    asset_id = Column(String, nullable=True)
    
    avg_entry_price = Column(Float, default=0.0)
    current_size = Column(Float, default=0.0)
    realized_pnl = Column(Float, default=0.0)
    
    wallet = relationship("Wallet", back_populates="positions")
    
class Trade(Base):
    __tablename__ = "trades"

    id = Column(String, primary_key=True)
    market_id = Column(String, ForeignKey("markets.id"))
    timestamp = Column(DateTime)
    maker_address = Column(String, ForeignKey("wallets.address"))
    taker_address = Column(String, ForeignKey("wallets.address"))
    side = Column(String)
    price = Column(Float)
    size = Column(Float)
    value_usdc = Column(Float)
    asset_id = Column(String)

    market = relationship("Market", back_populates="trades")
    
    # Indexes for common queries
    __table_args__ = (
        Index("idx_trade_timestamp", "timestamp"),
        Index("idx_trade_taker", "taker_address"),
    )
