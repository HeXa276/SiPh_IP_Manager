from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum as SQLEnum, CheckConstraint, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class DeviceStatus(str, enum.Enum):
    """Device status"""
    DRAFT = "draft"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    ARCHIVED = "archived"


class Device(Base):
    """Device model"""
    __tablename__ = "devices"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    description = Column(Text)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    current_version = Column(String(20), nullable=False)
    status = Column(SQLEnum(DeviceStatus), nullable=False, default=DeviceStatus.DRAFT, index=True)
    fab_name = Column(String(50))
    tapeout_run = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    owner = relationship("User", foreign_keys=[owner_id], back_populates="owned_devices")
    reviewer = relationship("User", foreign_keys=[reviewed_by], back_populates="reviewed_devices")
    versions = relationship("DeviceVersion", back_populates="device", cascade="all, delete-orphan")
    tickets = relationship("Ticket", back_populates="device")
    
    __table_args__ = (
        CheckConstraint("status IN ('draft', 'pending_review', 'approved', 'rejected', 'archived')", name="check_device_status"),
    )
    
    def __repr__(self):
        return f"<Device(id={self.id}, name={self.name}, version={self.current_version})>"


class DeviceVersion(Base):
    """Device version model"""
    __tablename__ = "device_versions"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True)
    version_number = Column(String(20), nullable=False)
    changelog = Column(Text)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(SQLEnum(DeviceStatus), nullable=False, default=DeviceStatus.DRAFT, index=True)
    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    review_comment = Column(Text)
    
    # Relationships
    device = relationship("Device", back_populates="versions")
    files = relationship("DeviceFile", back_populates="device_version", cascade="all, delete-orphan")
    
    __table_args__ = (
        CheckConstraint("status IN ('draft', 'pending_review', 'approved', 'rejected')", name="check_version_status"),
    )
    
    def __repr__(self):
        return f"<DeviceVersion(id={self.id}, device_id={self.device_id}, version={self.version_number})>"


class DeviceFile(Base):
    """Device file model"""
    __tablename__ = "device_files"
    
    id = Column(Integer, primary_key=True, index=True)
    device_version_id = Column(Integer, ForeignKey("device_versions.id", ondelete="CASCADE"), nullable=False, index=True)
    file_type = Column(String(20), nullable=False, index=True)  # gds_blackbox, gds_whitebox, documentation, other
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)  # Size in bytes
    mime_type = Column(String(100))
    uploader_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    is_public = Column(Boolean, default=False)
    
    # Relationships
    device_version = relationship("DeviceVersion", back_populates="files")
    
    __table_args__ = (
        CheckConstraint("file_type IN ('gds_blackbox', 'gds_whitebox', 'documentation', 'other')", name="check_file_type"),
    )
    
    def __repr__(self):
        return f"<DeviceFile(id={self.id}, file_name={self.file_name}, file_type={self.file_type})>"

