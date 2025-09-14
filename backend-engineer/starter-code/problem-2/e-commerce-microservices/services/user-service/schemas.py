from pydantic import BaseModel, EmailStr, validator
from typing import Optional, Dict, Any
from datetime import datetime


class UserCreateRequest(BaseModel):
    """Request schema for user registration."""
    email: EmailStr
    username: str
    password: str
    full_name: Optional[str] = None
    
    @validator('username')
    def username_alphanumeric(cls, v):
        if not v.replace('_', '').replace('-', '').isalnum():
            raise ValueError('Username must be alphanumeric (can include _ and -)')
        if len(v) < 3 or len(v) > 50:
            raise ValueError('Username must be between 3 and 50 characters')
        return v
    
    @validator('password')
    def password_validation(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        return v


class UserUpdateRequest(BaseModel):
    """Request schema for user profile updates."""
    full_name: Optional[str] = None
    username: Optional[str] = None
    
    @validator('username')
    def username_alphanumeric(cls, v):
        if v is not None:
            if not v.replace('_', '').replace('-', '').isalnum():
                raise ValueError('Username must be alphanumeric (can include _ and -)')
            if len(v) < 3 or len(v) > 50:
                raise ValueError('Username must be between 3 and 50 characters')
        return v


class UserResponse(BaseModel):
    """Response schema for user data."""
    id: str
    email: str
    username: str
    full_name: Optional[str] = None
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    """Request schema for user login."""
    email_or_username: str
    password: str


class LoginResponse(BaseModel):
    """Response schema for login."""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class PreferencesUpdateRequest(BaseModel):
    """Request schema for updating user preferences."""
    email_notifications: Optional[bool] = None
    sms_notifications: Optional[bool] = None
    preferred_currency: Optional[str] = None
    preferred_language: Optional[str] = None
    additional_preferences: Optional[Dict[str, Any]] = None
    
    @validator('preferred_currency')
    def validate_currency(cls, v):
        if v is not None:
            # Simple validation for currency codes
            if len(v) != 3 or not v.isalpha():
                raise ValueError('Currency must be a 3-letter code')
        return v.upper() if v else v
    
    @validator('preferred_language')
    def validate_language(cls, v):
        if v is not None:
            # Simple validation for language codes
            if not v.replace('-', '').replace('_', '').isalnum() or len(v) < 2:
                raise ValueError('Invalid language code format')
        return v


class PreferencesResponse(BaseModel):
    """Response schema for user preferences."""
    id: str
    user_id: str
    email_notifications: bool
    sms_notifications: bool
    preferred_currency: str
    preferred_language: str
    additional_preferences: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UserWithPreferencesResponse(BaseModel):
    """Response schema for user with preferences."""
    user: UserResponse
    preferences: Optional[PreferencesResponse] = None


class PasswordChangeRequest(BaseModel):
    """Request schema for password change."""
    current_password: str
    new_password: str
    
    @validator('new_password')
    def password_validation(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        return v
