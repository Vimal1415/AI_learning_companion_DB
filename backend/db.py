# backend/db.py

import os
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
from dotenv import load_dotenv

load_dotenv()

# ... (Database URL and Engine setup are fine here) ...
DATABASE_URL="postgresql+asyncpg://postgres:jlZpFYdlV86VEmRf@db.lfxrhnjfvkynknsfxnyj.supabase.co:5432/postgres"
engine = create_async_engine(
    DATABASE_URL,
    echo=True, 
    future=True
)

SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# 1. DEFINE BASE FIRST!
Base = declarative_base()

# 2. NOW, IMPORT MODELS (They need Base to run their code)
# This step registers all your table definitions with Base.metadata
from backend.models.mcq_model import MCQDB # <-- Moved down
from backend.models.attempt_db import AttemptDB # <-- Moved down

# ------------------------
# NEW: Create all tables
# ------------------------
async def init_db():
    """
    Creates all SQLAlchemy tables in the database.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# ------------------------
# FastAPI dependency
# ------------------------
async def get_session():
    async with SessionLocal() as session:
        yield session