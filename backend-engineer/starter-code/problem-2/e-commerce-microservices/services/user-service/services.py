import sys
import os
from typing import Optional
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession

# Add shared modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../../'))
from fastapi import HTTPException, status
from shared.auth.password import password_handler
from shared.auth.jwt_handler import jwt_handler
from shared.messaging import EventPublisher, EventType

from models import User, UserPreferences
from schemas import (
    UserCreateRequest, UserUpdateRequest, LoginRequest, 
    PreferencesUpdateRequest, PasswordChangeRequest
)


class UserService:
    """Service for user management operations."""
    
    def __init__(self):
        self.event_publisher = EventPublisher("user-service")
    
    async def create_user(self, user_data: UserCreateRequest, db: AsyncSession) -> User:
        """Create a new user."""
        # Check if user already exists
        existing_user = await self.get_user_by_email_or_username(
            user_data.email, user_data.username, db
        )
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email or username already exists"
            )
        
        # Hash password
        hashed_password = password_handler.hash_password(user_data.password)
        
        # Create user
        user = User(
            email=user_data.email,
            username=user_data.username,
            full_name=user_data.full_name,
            hashed_password=hashed_password,
            is_active=True,
            is_verified=False
        )
        
        db.add(user)
        await db.commit()
        await db.refresh(user)
        
        # Create default preferences
        preferences = UserPreferences(
            user_id=user.id,
            email_notifications=True,
            sms_notifications=False,
            preferred_currency="USD",
            preferred_language="en-US",
            additional_preferences={}
        )
        
        db.add(preferences)
        await db.commit()
        
        # Publish user registration event
        await self.event_publisher.publish_user_registered({
            "user_id": user.id,
            "email": user.email,
            "username": user.username
        })
        
        return user
    
    async def get_user_by_id(self, user_id: str, db: AsyncSession) -> Optional[User]:
        """Get user by ID."""
        result = await db.execute(
            select(User).where(User.id == user_id, User.is_active == True)
        )
        return result.scalar_one_or_none()
    
    async def get_user_by_email_or_username(
        self, 
        email: str, 
        username: str, 
        db: AsyncSession
    ) -> Optional[User]:
        """Get user by email or username."""
        result = await db.execute(
            select(User).where(
                or_(User.email == email, User.username == username),
                User.is_active == True
            )
        )
        return result.scalar_one_or_none()
    
    async def update_user(
        self, 
        user_id: str, 
        user_data: UserUpdateRequest, 
        db: AsyncSession
    ) -> User:
        """Update user profile."""
        user = await self.get_user_by_id(user_id, db)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Check for username conflicts if updating username
        if user_data.username and user_data.username != user.username:
            existing_user = await db.execute(
                select(User).where(
                    User.username == user_data.username,
                    User.id != user_id,
                    User.is_active == True
                )
            )
            if existing_user.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username already taken"
                )
        
        # Update user fields
        if user_data.full_name is not None:
            user.full_name = user_data.full_name
        if user_data.username is not None:
            user.username = user_data.username
        
        await db.commit()
        await db.refresh(user)
        
        return user
    
    async def change_password(
        self, 
        user_id: str, 
        password_data: PasswordChangeRequest, 
        db: AsyncSession
    ) -> bool:
        """Change user password."""
        user = await self.get_user_by_id(user_id, db)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Verify current password
        if not password_handler.verify_password(
            password_data.current_password, 
            user.hashed_password
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect"
            )
        
        # Update password
        user.hashed_password = password_handler.hash_password(password_data.new_password)
        await db.commit()
        
        return True


class PreferencesService:
    """Service for user preferences management."""
    
    async def get_user_preferences(
        self, 
        user_id: str, 
        db: AsyncSession
    ) -> Optional[UserPreferences]:
        """Get user preferences."""
        result = await db.execute(
            select(UserPreferences).where(UserPreferences.user_id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def update_user_preferences(
        self, 
        user_id: str, 
        preferences_data: PreferencesUpdateRequest, 
        db: AsyncSession
    ) -> UserPreferences:
        """Update user preferences."""
        # Get or create preferences
        preferences = await self.get_user_preferences(user_id, db)
        
        if not preferences:
            # Create default preferences if they don't exist
            preferences = UserPreferences(
                user_id=user_id,
                email_notifications=True,
                sms_notifications=False,
                preferred_currency="USD",
                preferred_language="en-US",
                additional_preferences={}
            )
            db.add(preferences)
        
        # Update preferences
        if preferences_data.email_notifications is not None:
            preferences.email_notifications = preferences_data.email_notifications
        if preferences_data.sms_notifications is not None:
            preferences.sms_notifications = preferences_data.sms_notifications
        if preferences_data.preferred_currency is not None:
            preferences.preferred_currency = preferences_data.preferred_currency
        if preferences_data.preferred_language is not None:
            preferences.preferred_language = preferences_data.preferred_language
        if preferences_data.additional_preferences is not None:
            preferences.additional_preferences = preferences_data.additional_preferences
        
        await db.commit()
        await db.refresh(preferences)
        
        return preferences


class AuthService:
    """Service for authentication operations."""
    
    def __init__(self):
        self.user_service = UserService()
    
    async def authenticate_user(
        self, 
        login_data: LoginRequest, 
        db: AsyncSession
    ) -> Optional[User]:
        """Authenticate user with email/username and password."""
        # Try to find user by email first, then by username
        result = await db.execute(
            select(User).where(
                or_(
                    User.email == login_data.email_or_username,
                    User.username == login_data.email_or_username
                ),
                User.is_active == True
            )
        )
        user = result.scalar_one_or_none()
        
        if not user:
            return None
        
        if not password_handler.verify_password(
            login_data.password, 
            user.hashed_password
        ):
            return None
        
        return user
    
    def create_access_token(self, user: User) -> str:
        """Create JWT access token for user."""
        token_data = {
            "sub": user.id,
            "email": user.email,
            "username": user.username
        }
        
        return jwt_handler.create_access_token(token_data)
