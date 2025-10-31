from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum as SQLEnum, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class TicketType(str, enum.Enum):
    """Ticket types"""
    WHITEBOX_ACCESS = "whitebox_access"
    VERSION_REVIEW = "version_review"
    OTHER = "other"


class TicketStatus(str, enum.Enum):
    """Ticket status"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class TicketPriority(str, enum.Enum):
    """Ticket priority"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class Ticket(Base):
    """Ticket model"""
    __tablename__ = "tickets"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False, index=True)
    device_version_id = Column(Integer, ForeignKey("device_versions.id"), nullable=True)
    requester_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    ticket_type = Column(SQLEnum(TicketType), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    status = Column(SQLEnum(TicketStatus), nullable=False, default=TicketStatus.PENDING, index=True)
    priority = Column(SQLEnum(TicketPriority), default=TicketPriority.MEDIUM)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    review_comment = Column(Text)
    
    # Relationships
    device = relationship("Device", back_populates="tickets")
    device_version = relationship("DeviceVersion")
    requester = relationship("User", foreign_keys=[requester_id], back_populates="created_tickets")
    reviewer = relationship("User", foreign_keys=[reviewed_by], back_populates="reviewed_tickets")
    attachments = relationship("TicketAttachment", back_populates="ticket", cascade="all, delete-orphan")
    
    __table_args__ = (
        CheckConstraint("status IN ('pending', 'approved', 'rejected', 'cancelled')", name="check_ticket_status"),
        CheckConstraint("priority IN ('low', 'medium', 'high', 'urgent')", name="check_ticket_priority"),
    )
    
    def __repr__(self):
        return f"<Ticket(id={self.id}, title={self.title}, status={self.status})>"


class TicketAttachment(Base):
    """Ticket attachment model"""
    __tablename__ = "ticket_attachments"
    
    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False, index=True)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    ticket = relationship("Ticket", back_populates="attachments")
    
    def __repr__(self):
        return f"<TicketAttachment(id={self.id}, file_name={self.file_name})>"


class ActivityLog(Base):
    """Activity log model"""
    __tablename__ = "activity_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    action_type = Column(String(50), nullable=False)
    resource_type = Column(String(50), nullable=False, index=True)
    resource_id = Column(Integer, index=True)
    details = Column(Text)  # JSON string
    ip_address = Column(String(45))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    user = relationship("User", back_populates="activity_logs")
    
    def __repr__(self):
        return f"<ActivityLog(id={self.id}, action={self.action_type}, resource={self.resource_type})>"

