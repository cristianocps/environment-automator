"""
Software catalog models.
"""
from sqlalchemy import Column, String, Text, Boolean, DateTime, Integer, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from app.database import Base


class Software(Base):
    __tablename__ = "software"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    identifier = Column(String(255), unique=True, nullable=False, index=True)  # e.g., "microsoft.vscode"
    name = Column(String(255), nullable=False)
    description = Column(Text)
    category = Column(String(100), index=True)
    official_website = Column(Text)
    logo_url = Column(Text)

    # Curation fields
    is_curated = Column(Boolean, default=False, index=True)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), index=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Status
    is_active = Column(Boolean, default=True)

    # Relationships
    creator = relationship("User", back_populates="software", foreign_keys=[created_by])
    installation_methods = relationship("InstallationMethod", back_populates="software", cascade="all, delete-orphan")
    tags = relationship("SoftwareTagMapping", back_populates="software", cascade="all, delete-orphan")
    configurations = relationship("ConfigurationSoftware", back_populates="software")

    __table_args__ = (
        CheckConstraint(
            "(is_curated = true AND created_by IS NULL) OR (is_curated = false AND created_by IS NOT NULL)",
            name="custom_software_owner"
        ),
    )

    def __repr__(self):
        return f"<Software {self.name}>"


class InstallationMethod(Base):
    __tablename__ = "installation_methods"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    software_id = Column(UUID(as_uuid=True), ForeignKey("software.id", ondelete="CASCADE"), nullable=False, index=True)

    # Platform and method
    platform = Column(String(50), nullable=False, index=True)  # 'windows', 'linux', 'macos', 'all'
    method_type = Column(String(50), nullable=False)  # 'package_manager', 'download', 'script'

    # Package Manager fields
    package_manager = Column(String(50))  # 'apt', 'yum', 'brew', 'chocolatey', 'winget'
    package_name = Column(String(255))

    # Download fields
    download_url = Column(Text)
    download_filename = Column(String(255))
    install_command = Column(Text)

    # Custom Script fields
    script_content = Column(Text)
    script_interpreter = Column(String(50))  # 'bash', 'powershell', 'python'

    # Metadata
    version = Column(String(100))
    is_default = Column(Boolean, default=False)
    priority = Column(Integer, default=0)
    checksum_sha256 = Column(String(64))

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    software = relationship("Software", back_populates="installation_methods")

    __table_args__ = (
        CheckConstraint(
            """
            (method_type = 'package_manager' AND package_manager IS NOT NULL AND package_name IS NOT NULL) OR
            (method_type = 'download' AND download_url IS NOT NULL) OR
            (method_type = 'script' AND script_content IS NOT NULL)
            """,
            name="valid_method"
        ),
    )

    def __repr__(self):
        return f"<InstallationMethod {self.method_type} for {self.software_id}>"


class SoftwareTag(Base):
    __tablename__ = "software_tags"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    software = relationship("SoftwareTagMapping", back_populates="tag")

    def __repr__(self):
        return f"<SoftwareTag {self.name}>"


class SoftwareTagMapping(Base):
    __tablename__ = "software_tag_mapping"

    software_id = Column(UUID(as_uuid=True), ForeignKey("software.id", ondelete="CASCADE"), primary_key=True)
    tag_id = Column(UUID(as_uuid=True), ForeignKey("software_tags.id", ondelete="CASCADE"), primary_key=True)

    # Relationships
    software = relationship("Software", back_populates="tags")
    tag = relationship("SoftwareTag", back_populates="software")
