import sys
import os

# Add shared modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../../'))

from sqlalchemy import String, Boolean, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from uuid import uuid4
from shared.database.models import TimestampedModel


class User(TimestampedModel):
    """User model."""
    
    __tablename__ = "users"
    
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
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
    full_name: Mapped[str] = mapped_column(
        String(100),
        nullable=True
    )
    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )
    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )
    
    # Relationship to preferences
    preferences: Mapped["UserPreferences"] = relationship(
        "UserPreferences",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )


class UserPreferences(TimestampedModel):
    """User preferences model."""
    
    __tablename__ = "user_preferences"
    
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36),
        nullable=False,
        index=True
    )
    
    # Notification preferences
    email_notifications: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )
    sms_notifications: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )
    
    # Shopping preferences
    preferred_currency: Mapped[str] = mapped_column(
        String(3),
        default="USD",
        nullable=False
    )
    preferred_language: Mapped[str] = mapped_column(
        String(5),
        default="en-US",
        nullable=False
    )
    
    # Additional preferences stored as JSON
    additional_preferences: Mapped[dict] = mapped_column(
        JSON,
        nullable=True,
        default={}
    )
    
    # Relationship to user
    user: Mapped["User"] = relationship(
        "User",
        back_populates="preferences"
    )
