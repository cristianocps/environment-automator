"""
Pydantic schemas for configuration management.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID


# Configuration Software Schemas

class ConfigurationSoftwareBase(BaseModel):
    """Base schema for configuration software."""
    software_id: UUID
    preferred_method_id: Optional[UUID] = None
    install_order: int = 0
    custom_parameters: Optional[Dict[str, Any]] = None


class ConfigurationSoftwareCreate(ConfigurationSoftwareBase):
    """Schema for adding software to configuration."""
    pass


class ConfigurationSoftwareUpdate(BaseModel):
    """Schema for updating configuration software."""
    preferred_method_id: Optional[UUID] = None
    install_order: Optional[int] = None
    custom_parameters: Optional[Dict[str, Any]] = None


class ConfigurationSoftwareResponse(ConfigurationSoftwareBase):
    """Response schema for configuration software."""
    id: UUID
    configuration_id: UUID
    created_at: datetime

    # Include software details
    software: Optional[Any] = None  # Will be populated with SoftwareResponse

    class Config:
        from_attributes = True


# Configuration Schemas

class ConfigurationBase(BaseModel):
    """Base configuration schema."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    platform: Optional[str] = Field(None, pattern="^(windows|linux|macos)$")
    is_public: bool = False


class ConfigurationCreate(ConfigurationBase):
    """Schema for creating a configuration."""
    pass


class ConfigurationUpdate(BaseModel):
    """Schema for updating a configuration."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    platform: Optional[str] = Field(None, pattern="^(windows|linux|macos)$")
    is_public: Optional[bool] = None


class ConfigurationResponse(ConfigurationBase):
    """Response schema for configuration."""
    id: UUID
    user_id: UUID
    access_token: str
    token_expires_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    last_used: Optional[datetime] = None

    class Config:
        from_attributes = True


class ConfigurationDetailResponse(ConfigurationResponse):
    """Detailed response schema with software list."""
    software: List[ConfigurationSoftwareResponse] = []
    software_count: int = 0

    class Config:
        from_attributes = True


class ConfigurationListResponse(BaseModel):
    """Response schema for paginated configuration list."""
    items: List[ConfigurationResponse]
    total: int
    page: int
    per_page: int
    total_pages: int


class ConfigurationTokenResponse(BaseModel):
    """Response schema for token regeneration."""
    access_token: str
    token_expires_at: Optional[datetime] = None


class ConfigurationCloneRequest(BaseModel):
    """Request schema for cloning a configuration."""
    new_name: Optional[str] = None
    include_software: bool = True


class SoftwareOrderUpdate(BaseModel):
    """Schema for updating software installation order."""
    software_items: List[Dict[str, Any]] = Field(
        ...,
        description="List of {software_id: UUID, install_order: int}"
    )


# Installation Script Fetch Schema

class InstallScriptConfigResponse(BaseModel):
    """Response schema for install script configuration fetch."""
    configuration: ConfigurationResponse
    software_list: List[Dict[str, Any]]
    dotfiles: List[Dict[str, Any]] = []
    environment_variables: List[Dict[str, Any]] = []
    shell_aliases: List[Dict[str, Any]] = []
    custom_scripts: List[Dict[str, Any]] = []

    class Config:
        from_attributes = True
