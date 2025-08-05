from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Integer, Text, func
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid

from app.db.base import Base

class User(Base):
    """
    User model representing application users.
    """
    __tablename__ = "users"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4,
        unique=True,
        index=True
    )
    email: Mapped[str] = mapped_column(
        String(255), 
        unique=True, 
        index=True, 
        nullable=False
    )
    username: Mapped[str] = mapped_column(
        String(50), 
        unique=True, 
        index=True, 
        nullable=False
    )
    hashed_password: Mapped[str] = mapped_column(
        String(255), 
        nullable=False
    )
    full_name: Mapped[Optional[str]] = mapped_column(
        String(100), 
        nullable=True
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean(), 
        default=True, 
        nullable=False
    )
    is_superuser: Mapped[bool] = mapped_column(
        Boolean(), 
        default=False, 
        nullable=False
    )
    email_verified: Mapped[bool] = mapped_column(
        Boolean(), 
        default=False, 
        nullable=False
    )
    last_login: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), 
        nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships
    journal_entries = relationship("JournalEntry", back_populates="user")
    agent_interactions = relationship("AgentInteraction", back_populates="user")
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email}, username={self.username})>"
    
    @property
    def is_authenticated(self) -> bool:
        return self.is_active
    
    @property
    def display_name(self) -> str:
        return self.full_name or self.username
    
    def verify_password(self, password: str) -> bool:
        from app.core.security import verify_password
        return verify_password(password, self.hashed_password)


class UserProfile(Base):
    """
    Extended user profile information.
    """
    __tablename__ = "user_profiles"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    user_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        index=True
    )
    
    # Astrology data
    birth_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), 
        nullable=True
    )
    birth_place: Mapped[Optional[str]] = mapped_column(
        String(255), 
        nullable=True
    )
    birth_time: Mapped[Optional[str]] = mapped_column(
        String(50), 
        nullable=True
    )
    
    # Preferences
    theme: Mapped[str] = mapped_column(
        String(20), 
        default="system", 
        nullable=False
    )
    language: Mapped[str] = mapped_column(
        String(10), 
        default="en", 
        nullable=False
    )
    
    # Additional info
    bio: Mapped[Optional[str]] = mapped_column(
        Text(), 
        nullable=True
    )
    avatar_url: Mapped[Optional[str]] = mapped_column(
        String(512), 
        nullable=True
    )
    
    # Privacy settings
    show_birth_data: Mapped[bool] = mapped_column(
        Boolean(), 
        default=False, 
        nullable=False
    )
    
    # Relationships
    user = relationship("User", back_populates="profile")
    
    def __repr__(self) -> str:
        return f"<UserProfile(user_id={self.user_id})>"


class UserSettings(Base):
    """
    User settings and preferences.
    """
    __tablename__ = "user_settings"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    user_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        index=True
    )
    
    # Notification preferences
    email_notifications: Mapped[bool] = mapped_column(
        Boolean(), 
        default=True, 
        nullable=False
    )
    push_notifications: Mapped[bool] = mapped_column(
        Boolean(), 
        default=True, 
        nullable=False
    )
    
    # Privacy settings
    analytics_enabled: Mapped[bool] = mapped_column(
        Boolean(), 
        default=True, 
        nullable=False
    )
    
    # App preferences
    dark_mode: Mapped[bool] = mapped_column(
        Boolean(), 
        default=False, 
        nullable=False
    )
    
    # Relationships
    user = relationship("User", back_populates="settings")
    
    def __repr__(self) -> str:
        return f"<UserSettings(user_id={self.user_id})>"


# Add relationships to User model
User.profile = relationship("UserProfile", back_populates="user", uselist=False)
User.settings = relationship("UserSettings", back_populates="user", uselist=False)
