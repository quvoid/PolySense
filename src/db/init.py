from src.db.base import engine, Base
from src.db.models import Market, Trade, Wallet
import logging

logger = logging.getLogger(__name__)

async def init_db():
    """
    Initializes the database by creating all tables defined in models.
    """
    logger.info("Initializing database...")
    async with engine.begin() as conn:
        # Create all tables (safe to run multiple times, checks existence)
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database initialized successfully.")
