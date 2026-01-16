"""
Pydantic schemas for software catalog.
"""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from datetime import datetime
from uuid import UUID


class InstallationMethodBase(BaseModel):
    """Base schema for installation method."""
    platform: str = Field(..., description="Platform: windows, linux, macos, or all")
    method_type: str = Field(..., description="Method type: package_manager, download, or script")

    # Package Manager fields
    package_manager: Optional[str] = Field(None, description="Package manager: apt, yum, brew, chocolatey, winget")
    package_name: Optional[str] = Field(None, description="Package name in the package manager")

    # Download fields
    download_url: Optional[str] = None
    download_filename: Optional[str] = None
    install_command: Optional[str] = Field(None, description="Command to run after download")

    # Custom Script fields
    script_content: Optional[str] = None
    script_interpreter: Optional[str] = Field(None, description="Interpreter: bash, powershell, python")

    # Metadata
    version: Optional[str] = None
    is_default: bool = False
    priority: int = 0
    checksum_sha256: Optional[str] = None


class InstallationMethodCreate(InstallationMethodBase):
    """Schema for creating an installation method."""
    pass


class InstallationMethodUpdate(BaseModel):
    """Schema for updating an installation method."""
    platform: Optional[str] = None
    method_type: Optional[str] = None
    package_manager: Optional[str] = None
    package_name: Optional[str] = None
    download_url: Optional[str] = None
    download_filename: Optional[str] = None
    install_command: Optional[str] = None
    script_content: Optional[str] = None
    script_interpreter: Optional[str] = None
    version: Optional[str] = None
    is_default: Optional[bool] = None
    priority: Optional[int] = None
    checksum_sha256: Optional[str] = None


class InstallationMethodResponse(InstallationMethodBase):
    """Response schema for installation method."""
    id: UUID
    software_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SoftwareBase(BaseModel):
    """Base schema for software."""
    identifier: str = Field(..., min_length=1, max_length=255, description="Unique identifier (e.g., 'microsoft.vscode')")
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    category: Optional[str] = Field(None, max_length=100)
    official_website: Optional[str] = None
    logo_url: Optional[str] = None


class SoftwareCreate(SoftwareBase):
    """Schema for creating software (custom software)."""
    pass


class SoftwareUpdate(BaseModel):
    """Schema for updating software."""
    identifier: Optional[str] = Field(None, min_length=1, max_length=255)
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    category: Optional[str] = None
    official_website: Optional[str] = None
    logo_url: Optional[str] = None


class SoftwareResponse(SoftwareBase):
    """Response schema for software."""
    id: UUID
    is_curated: bool
    created_by: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime
    is_active: bool

    class Config:
        from_attributes = True


class SoftwareDetailResponse(SoftwareResponse):
    """Detailed response schema for software including installation methods."""
    installation_methods: List[InstallationMethodResponse] = []

    class Config:
        from_attributes = True


class SoftwareListResponse(BaseModel):
    """Response schema for paginated software list."""
    items: List[SoftwareResponse]
    total: int
    page: int
    per_page: int
    total_pages: int


class SoftwareSearchRequest(BaseModel):
    """Request schema for software search."""
    query: str = Field(..., min_length=1)
    category: Optional[str] = None
    platform: Optional[str] = None
    page: int = Field(1, ge=1)
    per_page: int = Field(20, ge=1, le=100)


class SoftwareTagResponse(BaseModel):
    """Response schema for software tag."""
    id: UUID
    name: str

    class Config:
        from_attributes = True
