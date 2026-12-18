from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)
from sqlalchemy.orm import DeclarativeBase
from app.config import settings


# Base class for all database models
class Base(DeclarativeBase):
    pass


# Create asynchronous database engine
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True
)


# Create session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)


# Database session dependency
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
