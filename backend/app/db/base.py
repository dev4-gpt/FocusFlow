from typing import Any, Dict, Optional, Type, TypeVar
from datetime import datetime
from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy import Column, DateTime, func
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
    poolclass=NullPool if settings.TESTING else None
)

# Create async session factory
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

# Base class for all models
Base = declarative_base()

class BaseMixin:
    """Base mixin for all models with common fields and methods."""
    
    id: Any
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    @declared_attr
    def __tablename__(cls) -> str:
        ""
        Generate __tablename__ automatically.
        Converts CamelCase class name to snake_case table name.
        """
        return ''.join(['_' + i.lower() if i.isupper() else i for i in cls.__name__]).lstrip('_')
    
    def to_dict(self, exclude: Optional[list] = None) -> Dict[str, Any]:
        """
        Convert model instance to dictionary.
        """
        if exclude is None:
            exclude = []
            
        return {
            column.name: getattr(self, column.name)
            for column in self.__table__.columns
            if column.name not in exclude
        }
    
    def update(self, **kwargs) -> None:
        """
        Update model instance with given attributes.
        """
        for key, value in kwargs.items():
            if hasattr(self, key) and value is not None:
                setattr(self, key, value)
    
    @classmethod
    async def get(cls, db: AsyncSession, id: Any) -> Optional['BaseMixin']:
        """
        Get a record by ID.
        """
        result = await db.execute(
            select(cls).where(cls.id == id)
        )
        return result.scalars().first()
    
    @classmethod
    async def create(cls, db: AsyncSession, **kwargs) -> 'BaseMixin':
        """
        Create a new record.
        """
        obj = cls(**kwargs)
        db.add(obj)
        await db.flush()
        return obj
    
    async def save(self, db: AsyncSession) -> None:
        """
        Save the current record.
        """
        db.add(self)
        await db.flush()
    
    async def delete(self, db: AsyncSession) -> None:
        """
        Delete the current record.
        """
        await db.delete(self)
        await db.flush()
    
    def __repr__(self) -> str:
        """
        String representation of the model.
        """
        return f"<{self.__class__.__name__}(id={self.id})>"

# Update Base with our mixin
Base = declarative_base(cls=BaseMixin)

# Dependency to get DB session
async def get_db() -> AsyncSession:
    """
    Dependency function that yields db sessions.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            await session.close()

# For type hints
ModelType = TypeVar("ModelType", bound=Base)

# Import all models here to ensure they are registered with SQLAlchemy
# This must be done after Base is defined
# The actual models will be imported in the application's __init__.py or models/__init__.py
