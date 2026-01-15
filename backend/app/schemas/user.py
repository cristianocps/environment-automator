"""
Pydantic schemas for user management.
"""
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from uuid import UUID


class UserStatsResponse(BaseModel):
    """Response schema for user statistics."""
    total_configurations: int
    total_installations: int
    total_custom_software: int
    last_installation: Optional[datetime] = None


class UserProfileResponse(BaseModel):
    """Response schema for user profile."""
    id: UUID
    email: EmailStr
    username: Optional[str] = None
    avatar_url: Optional[str] = None
    oauth_provider: str
    created_at: datetime
    last_login: Optional[datetime] = None
    stats: Optional[UserStatsResponse] = None

    class Config:
        from_attributes = True
