"""
Software collection models for templates/presets.
"""
from sqlalchemy import Column, String, Text, Boolean, DateTime, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from app.database import Base


class SoftwareCollection(Base):
    __tablename__ = "software_collections"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    category = Column(String(100), index=True)  # e.g., "backend", "frontend", "data-science"

    # Visibility
    is_public = Column(Boolean, default=False, index=True)
    is_featured = Column(Boolean, default=False, index=True)  # Featured collections show first

    # Ownership
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    creator = relationship("User", back_populates="software_collections")
    software_items = relationship("CollectionSoftware", back_populates="collection", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<SoftwareCollection {self.name}>"


class CollectionSoftware(Base):
    __tablename__ = "collection_software"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    collection_id = Column(UUID(as_uuid=True), ForeignKey("software_collections.id", ondelete="CASCADE"), nullable=False, index=True)
    software_id = Column(UUID(as_uuid=True), ForeignKey("software.id", ondelete="CASCADE"), nullable=False, index=True)

    # Optional order for display
    display_order = Column(Integer, default=0)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    collection = relationship("SoftwareCollection", back_populates="software_items")
    software = relationship("Software")

    def __repr__(self):
        return f"<CollectionSoftware collection={self.collection_id} software={self.software_id}>"
