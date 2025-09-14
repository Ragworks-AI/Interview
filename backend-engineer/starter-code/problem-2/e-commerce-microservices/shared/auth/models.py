from pydantic import BaseModel
from typing import Optional


class TokenData(BaseModel):
    """Token data extracted from JWT."""
    user_id: str
    email: Optional[str] = None


class UserClaims(BaseModel):
    """User claims from authenticated token."""
    user_id: str
    email: Optional[str] = None


class Token(BaseModel):
    """Token response model."""
    access_token: str
    token_type: str = "bearer"
