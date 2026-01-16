"""
User model for authentication.
"""
from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100))
    avatar_url = Column(String)

    # OAuth fields
    oauth_provider = Column(String(50), nullable=False)  # 'github' or 'google'
    oauth_id = Column(String(255), nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))

    # Status
    is_active = Column(Boolean, default=True)

    # Relationships
    software = relationship("Software", back_populates="creator", foreign_keys="Software.created_by")
    configurations = relationship("Configuration", back_populates="user", cascade="all, delete-orphan")
    software_collections = relationship("SoftwareCollection", back_populates="creator", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User {self.email}>"
