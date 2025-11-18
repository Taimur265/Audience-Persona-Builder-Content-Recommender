from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy import create_engine
from app.core.config import settings

# Sync engine for Alembic migrations
sync_engine = create_engine(settings.DATABASE_URL)

# Async engine for application
async_engine = create_async_engine(settings.ASYNC_DATABASE_URL, echo=settings.DEBUG)

# Session factories
AsyncSessionLocal = sessionmaker(
    async_engine, class_=AsyncSession, expire_on_commit=False
)

Base = declarative_base()


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
