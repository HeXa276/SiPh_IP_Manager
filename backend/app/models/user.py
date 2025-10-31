from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class UserRole(str, enum.Enum):
    """User roles"""
    TEAM_LEADER = "team_leader"
    DEVICE_OWNER = "device_owner"
    LAYOUT_ENGINEER = "layout_engineer"


class User(Base):
    """User model"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(SQLEnum(UserRole), nullable=False)
    full_name = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    owned_devices = relationship("Device", back_populates="owner", foreign_keys="Device.owner_id")
    created_tickets = relationship("Ticket", back_populates="requester", foreign_keys="Ticket.requester_id")
    reviewed_devices = relationship("Device", back_populates="reviewer", foreign_keys="Device.reviewed_by")
    reviewed_tickets = relationship("Ticket", back_populates="reviewer", foreign_keys="Ticket.reviewed_by")
    activity_logs = relationship("ActivityLog", back_populates="user")
    
    def __repr__(self):
        return f"<User(id={self.id}, username={self.username}, role={self.role})>"

