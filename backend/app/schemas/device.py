from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from app.models.device import DeviceStatus


class DeviceBase(BaseModel):
    """Base device schema"""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    fab_name: Optional[str] = Field(None, max_length=50)
    tapeout_run: Optional[str] = Field(None, max_length=50)


class DeviceCreate(DeviceBase):
    """Schema for creating a device"""
    pass


class DeviceUpdate(BaseModel):
    """Schema for updating a device"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    fab_name: Optional[str] = Field(None, max_length=50)
    tapeout_run: Optional[str] = Field(None, max_length=50)


class DeviceResponse(DeviceBase):
    """Schema for device response"""
    id: int
    owner_id: int
    current_version: str
    status: DeviceStatus
    created_at: datetime
    updated_at: datetime
    reviewed_by: Optional[int] = None
    reviewed_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class DeviceVersionBase(BaseModel):
    """Base device version schema"""
    version_number: str = Field(..., min_length=1, max_length=20)
    changelog: Optional[str] = None


class DeviceVersionCreate(DeviceVersionBase):
    """Schema for creating a device version"""
    device_id: int


class DeviceVersionUpdate(BaseModel):
    """Schema for updating a device version"""
    changelog: Optional[str] = None


class DeviceVersionResponse(DeviceVersionBase):
    """Schema for device version response"""
    id: int
    device_id: int
    created_by: int
    created_at: datetime
    status: DeviceStatus
    reviewed_by: Optional[int] = None
    reviewed_at: Optional[datetime] = None
    review_comment: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class DeviceFileBase(BaseModel):
    """Base device file schema"""
    file_type: str = Field(..., pattern="^(gds_blackbox|gds_whitebox|documentation|other)$")
    file_name: str = Field(..., min_length=1, max_length=255)
    is_public: bool = False


class DeviceFileCreate(DeviceFileBase):
    """Schema for creating a device file"""
    device_version_id: int


class DeviceFileResponse(DeviceFileBase):
    """Schema for device file response"""
    id: int
    device_version_id: int
    file_path: str
    file_size: Optional[int] = None
    mime_type: Optional[str] = None
    uploader_id: int
    uploaded_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class DeviceSubmitReview(BaseModel):
    """Schema for submitting device for review"""
    comment: Optional[str] = None

