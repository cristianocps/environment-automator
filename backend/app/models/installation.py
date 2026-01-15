"""
Installation tracking models.
"""
from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from app.database import Base


class InstallationSession(Base):
    __tablename__ = "installation_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    configuration_id = Column(UUID(as_uuid=True), ForeignKey("configurations.id", ondelete="CASCADE"), nullable=False, index=True)

    # Machine info
    hostname = Column(String(255))
    platform = Column(String(50))
    platform_version = Column(String(100))
    architecture = Column(String(50))

    # Session status
    status = Column(String(50), default='running', index=True)  # 'running', 'completed', 'failed', 'cancelled'
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))

    # Statistics
    total_items = Column(Integer, default=0)
    completed_items = Column(Integer, default=0)
    failed_items = Column(Integer, default=0)

    # Script version
    script_version = Column(String(50))

    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    configuration = relationship("Configuration", back_populates="installations")
    logs = relationship("InstallationLog", back_populates="session", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<InstallationSession {self.id} - {self.status}>"


class InstallationLog(Base):
    __tablename__ = "installation_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("installation_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    software_id = Column(UUID(as_uuid=True), ForeignKey("software.id", ondelete="SET NULL"), index=True)

    item_type = Column(String(50), nullable=False)  # 'software', 'dotfile', 'env_var', 'alias', 'script'
    item_name = Column(String(255), nullable=False)

    status = Column(String(50), default='pending', index=True)  # 'pending', 'running', 'success', 'failed', 'skipped'

    method_used = Column(String(100))  # Which installation method was used

    # Logs
    output = Column(Text)  # Standard output
    error_output = Column(Text)  # Error output

    # Timing
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    duration_seconds = Column(Integer)

    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    session = relationship("InstallationSession", back_populates="logs")

    def __repr__(self):
        return f"<InstallationLog {self.item_name} - {self.status}>"
