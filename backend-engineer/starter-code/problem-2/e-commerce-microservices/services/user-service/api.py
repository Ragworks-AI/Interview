import sys
import os
from typing import List, Optional

# Add shared modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../../'))

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import get_database_session
from shared.auth import get_current_user, UserClaims
from services import UserService, AuthService, PreferencesService
from schemas import (
    UserCreateRequest, UserResponse, UserUpdateRequest,
    LoginRequest, LoginResponse, PreferencesResponse, 
    PreferencesUpdateRequest, PasswordChangeRequest
)

# Initialize services
user_service = UserService()
auth_service = AuthService()
preferences_service = PreferencesService()

# Create routers
auth_router = APIRouter()
users_router = APIRouter()


@auth_router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(
    user_data: UserCreateRequest,
    db: AsyncSession = Depends(get_database_session)
):
    """Register a new user."""
    try:
        user = await user_service.create_user(user_data, db)
        return UserResponse.from_orm(user)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create user: {str(e)}"
        )


@auth_router.post("/login", response_model=LoginResponse)
async def login_user(
    login_data: LoginRequest,
    db: AsyncSession = Depends(get_database_session)
):
    """Authenticate user and return access token."""
    user = await auth_service.authenticate_user(login_data, db)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email/username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = auth_service.create_access_token(user)
    
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.from_orm(user)
    )


@users_router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: UserClaims = Depends(get_current_user),
    db: AsyncSession = Depends(get_database_session)
):
    """Get current user's profile."""
    user = await user_service.get_user_by_id(current_user.user_id, db)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse.from_orm(user)


@users_router.put("/me", response_model=UserResponse)
async def update_current_user_profile(
    user_data: UserUpdateRequest,
    current_user: UserClaims = Depends(get_current_user),
    db: AsyncSession = Depends(get_database_session)
):
    """Update current user's profile."""
    user = await user_service.update_user(current_user.user_id, user_data, db)
    return UserResponse.from_orm(user)


@users_router.post("/me/change-password")
async def change_password(
    password_data: PasswordChangeRequest,
    current_user: UserClaims = Depends(get_current_user),
    db: AsyncSession = Depends(get_database_session)
):
    """Change current user's password."""
    success = await user_service.change_password(current_user.user_id, password_data, db)
    
    if success:
        return {"message": "Password changed successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to change password"
        )


@users_router.get("/{user_id}", response_model=UserResponse)
async def get_user_profile(
    user_id: str,
    current_user: UserClaims = Depends(get_current_user),
    db: AsyncSession = Depends(get_database_session)
):
    """Get user profile by ID (public information only)."""
    user = await user_service.get_user_by_id(user_id, db)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Return limited public information
    return UserResponse.from_orm(user)


@users_router.get("/me/preferences", response_model=PreferencesResponse)
async def get_user_preferences(
    current_user: UserClaims = Depends(get_current_user),
    db: AsyncSession = Depends(get_database_session)
):
    """Get current user's preferences."""
    preferences = await preferences_service.get_user_preferences(current_user.user_id, db)
    
    if not preferences:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User preferences not found"
        )
    
    return PreferencesResponse.from_orm(preferences)


@users_router.put("/me/preferences", response_model=PreferencesResponse)
async def update_user_preferences(
    preferences_data: PreferencesUpdateRequest,
    current_user: UserClaims = Depends(get_current_user),
    db: AsyncSession = Depends(get_database_session)
):
    """Update current user's preferences."""
    preferences = await preferences_service.update_user_preferences(
        current_user.user_id, preferences_data, db
    )
    return PreferencesResponse.from_orm(preferences)
