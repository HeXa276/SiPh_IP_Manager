from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from app.models.ticket import TicketType, TicketStatus, TicketPriority


class TicketBase(BaseModel):
    """Base ticket schema"""
    ticket_type: TicketType
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    priority: TicketPriority = TicketPriority.MEDIUM


class TicketCreate(TicketBase):
    """Schema for creating a ticket"""
    device_id: int
    device_version_id: Optional[int] = None


class TicketUpdate(BaseModel):
    """Schema for updating a ticket"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    priority: Optional[TicketPriority] = None
    status: Optional[TicketStatus] = None


class TicketResponse(TicketBase):
    """Schema for ticket response"""
    id: int
    device_id: int
    device_version_id: Optional[int] = None
    requester_id: int
    status: TicketStatus
    created_at: datetime
    updated_at: datetime
    reviewed_by: Optional[int] = None
    reviewed_at: Optional[datetime] = None
    review_comment: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class TicketReview(BaseModel):
    """Schema for reviewing a ticket"""
    approve: bool
    comment: Optional[str] = None


class TicketAttachmentResponse(BaseModel):
    """Schema for ticket attachment response"""
    id: int
    ticket_id: int
    file_name: str
    file_path: str
    uploaded_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class ActivityLogResponse(BaseModel):
    """Schema for activity log response"""
    id: int
    user_id: Optional[int] = None
    action_type: str
    resource_type: str
    resource_id: Optional[int] = None
    details: Optional[str] = None
    ip_address: Optional[str] = None
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

