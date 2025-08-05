from typing import Optional, List, Dict, Any, Union
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import or_, update, delete
import uuid

from app.models.user import User, UserProfile, UserSettings
from app.schemas.auth import UserCreate, UserResponse, UserInDB
from app.core.security import get_password_hash, verify_password

class UserService:
    """
    Service for handling user-related operations.
    """
    
    async def get(self, db: AsyncSession, user_id: str) -> Optional[User]:
        """
        Get a user by ID.
        """
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalars().first()
    
    async def get_by_email(self, db: AsyncSession, email: str) -> Optional[User]:
        """
        Get a user by email.
        """
        result = await db.execute(
            select(User).where(User.email == email)
        )
        return result.scalars().first()
    
    async def get_by_username(self, db: AsyncSession, username: str) -> Optional[User]:
        """
        Get a user by username.
        """
        result = await db.execute(
            select(User).where(User.username == username)
        )
        return result.scalars().first()
    
    async def create(self, db: AsyncSession, user_data: Dict[str, Any]) -> User:
        """
        Create a new user.
        """
        # Extract password if present
        password = user_data.pop("password", None)
        hashed_password = None
        if password:
            hashed_password = get_password_hash(password)
        
        # Create user
        db_user = User(
            **user_data,
            hashed_password=hashed_password or ""
        )
        
        db.add(db_user)
        await db.flush()
        
        # Create user profile
        profile = UserProfile(user_id=db_user.id)
        db.add(profile)
        
        # Create user settings
        settings = UserSettings(user_id=db_user.id)
        db.add(settings)
        
        await db.commit()
        await db.refresh(db_user)
        
        return db_user
    
    async def update(
        self, 
        db: AsyncSession, 
        user_id: str, 
        user_data: Dict[str, Any]
    ) -> Optional[User]:
        """
        Update a user.
        """
        # Handle password update
        if "password" in user_data:
            hashed_password = get_password_hash(user_data["password"])
            user_data["hashed_password"] = hashed_password
            del user_data["password"]
        
        # Update user
        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(**user_data)
            .returning(User)
        )
        
        result = await db.execute(stmt)
        await db.commit()
        
        return result.scalars().first()
    
    async def delete(self, db: AsyncSession, user_id: str) -> bool:
        """
        Delete a user by ID.
        """
        stmt = delete(User).where(User.id == user_id)
        result = await db.execute(stmt)
        await db.commit()
        
        return result.rowcount > 0
    
    async def authenticate(
        self, 
        db: AsyncSession, 
        email: str, 
        password: str
    ) -> Optional[User]:
        """
        Authenticate a user by email and password.
        """
        user = await self.get_by_email(db, email)
        if not user:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        return user
    
    async def update_last_login(self, db: AsyncSession, user_id: str) -> None:
        """
        Update the last login timestamp for a user.
        """
        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(last_login=datetime.now(timezone.utc))
        )
        
        await db.execute(stmt)
        await db.commit()
    
    async def update_password(
        self, 
        db: AsyncSession, 
        user_id: str, 
        new_password: str
    ) -> bool:
        """
        Update a user's password.
        """
        hashed_password = get_password_hash(new_password)
        
        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(hashed_password=hashed_password)
        )
        
        result = await db.execute(stmt)
        await db.commit()
        
        return result.rowcount > 0
    
    async def verify_email(self, db: AsyncSession, user_id: str) -> bool:
        """
        Mark a user's email as verified.
        """
        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(email_verified=True)
        )
        
        result = await db.execute(stmt)
        await db.commit()
        
        return result.rowcount > 0
    
    async def update_profile(
        self, 
        db: AsyncSession, 
        user_id: str, 
        profile_data: Dict[str, Any]
    ) -> Optional[UserProfile]:
        """
        Update a user's profile.
        """
        stmt = (
            update(UserProfile)
            .where(UserProfile.user_id == user_id)
            .values(**profile_data)
            .returning(UserProfile)
        )
        
        result = await db.execute(stmt)
        await db.commit()
        
        return result.scalars().first()
    
    async def update_settings(
        self, 
        db: AsyncSession, 
        user_id: str, 
        settings_data: Dict[str, Any]
    ) -> Optional[UserSettings]:
        """
        Update a user's settings.
        """
        stmt = (
            update(UserSettings)
            .where(UserSettings.user_id == user_id)
            .values(**settings_data)
            .returning(UserSettings)
        )
        
        result = await db.execute(stmt)
        await db.commit()
        
        return result.scalars().first()
    
    async def search(
        self, 
        db: AsyncSession, 
        query: str, 
        skip: int = 0, 
        limit: int = 10
    ) -> List[User]:
        """
        Search for users by email or username.
        """
        search = f"%{query}%"
        
        stmt = (
            select(User)
            .where(
                or_(
                    User.email.ilike(search),
                    User.username.ilike(search)
                )
            )
            .offset(skip)
            .limit(limit)
        )
        
        result = await db.execute(stmt)
        return result.scalars().all()
    
    async def get_profile(
        self, 
        db: AsyncSession, 
        user_id: str
    ) -> Optional[UserProfile]:
        """
        Get a user's profile.
        """
        stmt = select(UserProfile).where(UserProfile.user_id == user_id)
        result = await db.execute(stmt)
        return result.scalars().first()
    
    async def get_settings(
        self, 
        db: AsyncSession, 
        user_id: str
    ) -> Optional[UserSettings]:
        """
        Get a user's settings.
        """
        stmt = select(UserSettings).where(UserSettings.user_id == user_id)
        result = await db.execute(stmt)
        return result.scalars().first()
