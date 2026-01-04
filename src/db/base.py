from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from config.settings import settings
import os

# Ensure data directory exists
DB_FOLDER = os.path.join(os.getcwd(), "data")
os.makedirs(DB_FOLDER, exist_ok=True)

DB_PATH = os.path.join(DB_FOLDER, "polysense.db")
DATABASE_URL = f"sqlite+aiosqlite:///{DB_PATH}"

# Create Async Engine
engine = create_async_engine(
    DATABASE_URL,
    echo=False, # Set to True for SQL query logging
)

# Async Session Factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)

class Base(DeclarativeBase):
    pass
