"""
Pydantic schemas for software collections.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime
from uuid import UUID


# Collection Software Schemas

class CollectionSoftwareBase(BaseModel):
    """Base schema for collection software."""
    software_id: UUID
    display_order: int = 0


class CollectionSoftwareCreate(CollectionSoftwareBase):
    """Schema for adding software to collection."""
    pass


class CollectionSoftwareResponse(CollectionSoftwareBase):
    """Response schema for collection software."""
    id: UUID
    collection_id: UUID
    created_at: datetime

    # Include software details
    software: Optional[Any] = None  # Will be populated with SoftwareResponse

    class Config:
        from_attributes = True


# Collection Schemas

class SoftwareCollectionBase(BaseModel):
    """Base collection schema."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    category: Optional[str] = Field(None, max_length=100)
    is_public: bool = False
    is_featured: bool = False


class SoftwareCollectionCreate(SoftwareCollectionBase):
    """Schema for creating a collection."""
    pass


class SoftwareCollectionUpdate(BaseModel):
    """Schema for updating a collection."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    category: Optional[str] = Field(None, max_length=100)
    is_public: Optional[bool] = None
    is_featured: Optional[bool] = None


class SoftwareCollectionResponse(SoftwareCollectionBase):
    """Response schema for collection."""
    id: UUID
    created_by: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SoftwareCollectionDetailResponse(SoftwareCollectionResponse):
    """Detailed response schema with software list."""
    software_items: List[CollectionSoftwareResponse] = []
    software_count: int = 0

    class Config:
        from_attributes = True


class SoftwareCollectionListResponse(BaseModel):
    """Response schema for paginated collection list."""
    items: List[SoftwareCollectionResponse]
    total: int
    page: int
    per_page: int
    total_pages: int


class ApplyCollectionRequest(BaseModel):
    """Request schema for applying a collection to a configuration."""
    collection_id: UUID
    starting_order: Optional[int] = None  # Where to insert in the installation order
