"""
Configuration models for user setups.
"""
from sqlalchemy import Column, String, Text, Boolean, DateTime, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from app.database import Base


class Configuration(Base):
    __tablename__ = "configurations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    name = Column(String(255), nullable=False)
    description = Column(Text)
    platform = Column(String(50))  # 'windows', 'linux', 'macos', NULL for auto-detect

    # Access control
    access_token = Column(String(255), unique=True, nullable=False, index=True)
    token_expires_at = Column(DateTime(timezone=True))  # NULL for no expiration
    is_public = Column(Boolean, default=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    last_used = Column(DateTime(timezone=True))

    # Relationships
    user = relationship("User", back_populates="configurations")
    software = relationship("ConfigurationSoftware", back_populates="configuration", cascade="all, delete-orphan")
    dotfiles = relationship("Dotfile", back_populates="configuration", cascade="all, delete-orphan")
    environment_variables = relationship("EnvironmentVariable", back_populates="configuration", cascade="all, delete-orphan")
    aliases = relationship("ShellAlias", back_populates="configuration", cascade="all, delete-orphan")
    custom_scripts = relationship("CustomScript", back_populates="configuration", cascade="all, delete-orphan")
    installations = relationship("InstallationSession", back_populates="configuration")

    def __repr__(self):
        return f"<Configuration {self.name}>"


class ConfigurationSoftware(Base):
    __tablename__ = "configuration_software"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    configuration_id = Column(UUID(as_uuid=True), ForeignKey("configurations.id", ondelete="CASCADE"), nullable=False, index=True)
    software_id = Column(UUID(as_uuid=True), ForeignKey("software.id", ondelete="CASCADE"), nullable=False, index=True)

    # Optional: Override installation method
    preferred_method_id = Column(UUID(as_uuid=True), ForeignKey("installation_methods.id", ondelete="SET NULL"))

    # Installation order (lower executes first)
    install_order = Column(Integer, default=0)

    # Custom parameters for this specific installation
    custom_parameters = Column(JSONB)

    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    configuration = relationship("Configuration", back_populates="software")
    software = relationship("Software", back_populates="configurations")

    def __repr__(self):
        return f"<ConfigurationSoftware {self.configuration_id}/{self.software_id}>"


class Dotfile(Base):
    __tablename__ = "dotfiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    configuration_id = Column(UUID(as_uuid=True), ForeignKey("configurations.id", ondelete="CASCADE"), nullable=False, index=True)

    name = Column(String(255), nullable=False)  # e.g., '.bashrc', '.vimrc'
    content = Column(Text, nullable=False)
    target_path = Column(Text, nullable=False)  # e.g., '~/.bashrc'
    platform = Column(String(50))  # 'windows', 'linux', 'macos', 'all'
    backup_existing = Column(Boolean, default=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    configuration = relationship("Configuration", back_populates="dotfiles")

    def __repr__(self):
        return f"<Dotfile {self.name}>"


class EnvironmentVariable(Base):
    __tablename__ = "environment_variables"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    configuration_id = Column(UUID(as_uuid=True), ForeignKey("configurations.id", ondelete="CASCADE"), nullable=False, index=True)

    name = Column(String(255), nullable=False)
    value = Column(Text, nullable=False)
    scope = Column(String(50), default='user')  # 'user' or 'system'
    platform = Column(String(50))  # 'windows', 'linux', 'macos', 'all'
    append_to_existing = Column(Boolean, default=False)  # For PATH-like variables

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    configuration = relationship("Configuration", back_populates="environment_variables")

    def __repr__(self):
        return f"<EnvironmentVariable {self.name}>"


class ShellAlias(Base):
    __tablename__ = "shell_aliases"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    configuration_id = Column(UUID(as_uuid=True), ForeignKey("configurations.id", ondelete="CASCADE"), nullable=False, index=True)

    name = Column(String(255), nullable=False)
    command = Column(Text, nullable=False)
    shell = Column(String(50))  # 'bash', 'zsh', 'powershell', 'all'
    platform = Column(String(50))  # 'windows', 'linux', 'macos', 'all'

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    configuration = relationship("Configuration", back_populates="aliases")

    def __repr__(self):
        return f"<ShellAlias {self.name}>"


class CustomScript(Base):
    __tablename__ = "custom_scripts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    configuration_id = Column(UUID(as_uuid=True), ForeignKey("configurations.id", ondelete="CASCADE"), nullable=False, index=True)

    name = Column(String(255), nullable=False)
    description = Column(Text)
    script_content = Column(Text, nullable=False)
    script_interpreter = Column(String(50), nullable=False)  # 'bash', 'powershell', 'python'
    platform = Column(String(50))  # 'windows', 'linux', 'macos', 'all'
    execution_order = Column(Integer, default=999, index=True)  # When to run
    run_as_admin = Column(Boolean, default=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    configuration = relationship("Configuration", back_populates="custom_scripts")

    def __repr__(self):
        return f"<CustomScript {self.name}>"
