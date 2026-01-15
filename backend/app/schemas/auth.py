"""
Pydantic schemas for authentication.
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class TokenResponse(BaseModel):
    """Response schema for token endpoints."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRefreshRequest(BaseModel):
    """Request schema for token refresh."""
    refresh_token: str


class UserBase(BaseModel):
    """Base user schema."""
    email: EmailStr
    username: Optional[str] = None


class UserCreate(UserBase):
    """Schema for creating a user."""
    oauth_provider: str
    oauth_id: str
    avatar_url: Optional[str] = None


class UserUpdate(BaseModel):
    """Schema for updating a user."""
    username: Optional[str] = None
    avatar_url: Optional[str] = None


class UserResponse(UserBase):
    """Response schema for user data."""
    id: UUID
    username: Optional[str] = None
    avatar_url: Optional[str] = None
    oauth_provider: str
    created_at: datetime
    last_login: Optional[datetime] = None
    is_active: bool

    class Config:
        from_attributes = True


class OAuthCallbackRequest(BaseModel):
    """Request schema for OAuth callback."""
    code: str
    state: Optional[str] = None
