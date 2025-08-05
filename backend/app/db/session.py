from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import NullPool

from app.core.config import settings

# Create async engine
engine = create_async_engine(
    settings.get_database_url(),
    echo=settings.DEBUG,
    future=True,
    pool_pre_ping=True,
    pool_recycle=3600,
    pool_size=10,
    max_overflow=20,
    poolclass=NullPool if settings.TESTING else None,
    connect_args={"server_settings": {"application_name": "focusflow_api"}}
)

# Create async session factory
async_session_factory = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

# Dependency to get DB session
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency function that yields db sessions.
    """
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            await session.close()

# For use in FastAPI dependency injection
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Get a database session for FastAPI dependency injection.
    """
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            await session.close()

# For use in scripts and testing
async def get_db_connection() -> AsyncGenerator[AsyncSession, None]:
    """
    Get a database connection for scripts and testing.
    """
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()

# For use with FastAPI lifespan
def create_db_and_tables():
    """
    Create database tables.
    
    Note: In production, you should use migrations instead.
    This is only for development and testing.
    """
    from sqlalchemy.ext.asyncio import AsyncEngine
    from app.db.base import Base
    
    async def _create_tables(engine: AsyncEngine):
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    
    import asyncio
    asyncio.run(_create_tables(engine))

# For testing
def override_get_db():
    """
    Override get_db for testing.
    """
    from .testing import TestingSessionLocal
    
    async def _get_db():
        try:
            db = TestingSessionLocal()
            yield db
            await db.commit()
        except Exception:
            await db.rollback()
            raise
        finally:
            await db.close()
    
    return _get_db
