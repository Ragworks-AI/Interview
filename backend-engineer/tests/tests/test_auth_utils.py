"""
Unit tests for authentication utilities.
"""
import pytest
from datetime import timedelta
from jose import jwt

from app.auth.password import verify_password, get_password_hash
from app.auth.auth import create_access_token
from app.config import settings


class TestPasswordUtils:
    """Test password hashing utilities."""

    def test_hash_password(self):
        """Test password hashing."""
        password = "testpassword123"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert isinstance(hashed, str)
        assert len(hashed) > 0

    def test_verify_correct_password(self):
        """Test verifying correct password."""
        password = "testpassword123"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True

    def test_verify_incorrect_password(self):
        """Test verifying incorrect password."""
        password = "testpassword123"
        wrong_password = "wrongpassword"
        hashed = get_password_hash(password)
        
        assert verify_password(wrong_password, hashed) is False


class TestJWTUtils:
    """Test JWT token utilities."""

    def test_create_access_token(self):
        """Test creating access token."""
        data = {"sub": "test_user_id"}
        token = create_access_token(data)
        
        assert isinstance(token, str)
        assert len(token) > 0
        
        # Decode and verify
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        assert payload["sub"] == data["sub"]
        assert "exp" in payload

    def test_create_access_token_with_expiration(self):
        """Test creating access token with custom expiration."""
        data = {"sub": "test_user_id"}
        expires_delta = timedelta(minutes=15)
        token = create_access_token(data, expires_delta)
        
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        assert payload["sub"] == data["sub"]
        assert "exp" in payload
