from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from typing import List, Optional
from app.core.database import get_db
from app.core.security import (
    get_current_user,
    require_device_owner_or_leader,
    require_team_leader,
)
from app.models.user import User
from app.models.device import Device, DeviceVersion, DeviceStatus
from app.schemas.device import (
    DeviceCreate,
    DeviceUpdate,
    DeviceResponse,
    DeviceVersionCreate,
    DeviceVersionResponse,
    DeviceSubmitReview,
)
from app.utils import log_activity
from app.core.config import settings

router = APIRouter(prefix="/devices", tags=["devices"])


@router.get("", response_model=List[DeviceResponse])
async def list_devices(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=settings.MAX_PAGE_SIZE),
    search: Optional[str] = Query(None, description="Search by name or description"),
    status_filter: Optional[DeviceStatus] = Query(None, alias="status"),
    fab_name: Optional[str] = Query(None),
    owner_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get list of devices with pagination and filtering"""
    query = db.query(Device)
    
    # Apply filters
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Device.name.ilike(search_term),
                Device.description.ilike(search_term),
            )
        )
    
    if status_filter:
        query = query.filter(Device.status == status_filter)
    
    if fab_name:
        query = query.filter(Device.fab_name == fab_name)
    
    if owner_id:
        query = query.filter(Device.owner_id == owner_id)
    
    # Apply pagination
    devices = query.order_by(Device.created_at.desc()).offset(skip).limit(limit).all()
    
    return devices


@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(
    device_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get device details by ID"""
    device = db.query(Device).filter(Device.id == device_id).first()
    
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    return device


@router.post("", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
async def create_device(
    device_data: DeviceCreate,
    current_user: User = Depends(require_device_owner_or_leader),
    db: Session = Depends(get_db),
):
    """Create a new device"""
    # Check if device name already exists
    existing_device = db.query(Device).filter(Device.name == device_data.name).first()
    if existing_device:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Device name already exists"
        )
    
    # Create device
    device = Device(
        name=device_data.name,
        description=device_data.description,
        owner_id=current_user.id,
        current_version="1.0.0",
        status=DeviceStatus.DRAFT,
        fab_name=device_data.fab_name,
        tapeout_run=device_data.tapeout_run,
    )
    
    db.add(device)
    db.commit()
    db.refresh(device)
    
    # Create initial version
    device_version = DeviceVersion(
        device_id=device.id,
        version_number="1.0.0",
        created_by=current_user.id,
        status=DeviceStatus.DRAFT,
    )
    db.add(device_version)
    db.commit()
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="create_device",
        resource_type="device",
        resource_id=device.id,
        ip_address=None,
    )
    
    return device


@router.put("/{device_id}", response_model=DeviceResponse)
async def update_device(
    device_id: int,
    device_data: DeviceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update device information"""
    device = db.query(Device).filter(Device.id == device_id).first()
    
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # Check permissions: only owner or team leader can update
    if device.owner_id != current_user.id and current_user.role != "team_leader":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only device owner or team leader can update device"
        )
    
    # Only allow update if device is in draft or rejected status
    if device.status not in [DeviceStatus.DRAFT, DeviceStatus.REJECTED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only update devices in draft or rejected status"
        )
    
    # Update fields
    if device_data.name is not None:
        # Check if new name conflicts with existing device
        existing = db.query(Device).filter(
            Device.name == device_data.name,
            Device.id != device_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Device name already exists"
            )
        device.name = device_data.name
    
    if device_data.description is not None:
        device.description = device_data.description
    
    if device_data.fab_name is not None:
        device.fab_name = device_data.fab_name
    
    if device_data.tapeout_run is not None:
        device.tapeout_run = device_data.tapeout_run
    
    db.commit()
    db.refresh(device)
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="update_device",
        resource_type="device",
        resource_id=device.id,
        ip_address=None,
    )
    
    return device


@router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_device(
    device_id: int,
    current_user: User = Depends(require_team_leader),
    db: Session = Depends(get_db),
):
    """Delete a device (soft delete by archiving)"""
    device = db.query(Device).filter(Device.id == device_id).first()
    
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # Archive device instead of hard delete
    device.status = DeviceStatus.ARCHIVED
    db.commit()
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="archive_device",
        resource_type="device",
        resource_id=device.id,
        ip_address=None,
    )
    
    return None


@router.post("/{device_id}/submit-review", response_model=DeviceResponse)
async def submit_device_for_review(
    device_id: int,
    review_data: DeviceSubmitReview,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Submit device for review"""
    device = db.query(Device).filter(Device.id == device_id).first()
    
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # Check permissions: only owner or team leader can submit
    if device.owner_id != current_user.id and current_user.role != "team_leader":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only device owner or team leader can submit for review"
        )
    
    # Only allow submission if device is in draft status
    if device.status != DeviceStatus.DRAFT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Device must be in draft status to submit for review"
        )
    
    # Update status
    device.status = DeviceStatus.PENDING_REVIEW
    
    # Update current version status
    current_version = db.query(DeviceVersion).filter(
        DeviceVersion.device_id == device_id,
        DeviceVersion.version_number == device.current_version
    ).first()
    
    if current_version:
        current_version.status = DeviceStatus.PENDING_REVIEW
    
    db.commit()
    db.refresh(device)
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="submit_device_review",
        resource_type="device",
        resource_id=device.id,
        details=f"Review comment: {review_data.comment}" if review_data.comment else None,
        ip_address=None,
    )
    
    return device


@router.post("/{device_id}/approve", response_model=DeviceResponse)
async def approve_device(
    device_id: int,
    review_data: DeviceSubmitReview,
    current_user: User = Depends(require_team_leader),
    db: Session = Depends(get_db),
):
    """Approve a device (team leader only)"""
    device = db.query(Device).filter(Device.id == device_id).first()
    
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    if device.status != DeviceStatus.PENDING_REVIEW:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Device must be in pending_review status"
        )
    
    # Update status
    device.status = DeviceStatus.APPROVED
    device.reviewed_by = current_user.id
    from datetime import datetime
    device.reviewed_at = datetime.utcnow()
    
    # Update current version status
    current_version = db.query(DeviceVersion).filter(
        DeviceVersion.device_id == device_id,
        DeviceVersion.version_number == device.current_version
    ).first()
    
    if current_version:
        current_version.status = DeviceStatus.APPROVED
        current_version.reviewed_by = current_user.id
        current_version.reviewed_at = datetime.utcnow()
        if review_data.comment:
            current_version.review_comment = review_data.comment
    
    db.commit()
    db.refresh(device)
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="approve_device",
        resource_type="device",
        resource_id=device.id,
        details=f"Review comment: {review_data.comment}" if review_data.comment else None,
        ip_address=None,
    )
    
    return device


@router.post("/{device_id}/reject", response_model=DeviceResponse)
async def reject_device(
    device_id: int,
    review_data: DeviceSubmitReview,
    current_user: User = Depends(require_team_leader),
    db: Session = Depends(get_db),
):
    """Reject a device (team leader only)"""
    device = db.query(Device).filter(Device.id == device_id).first()
    
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    if device.status != DeviceStatus.PENDING_REVIEW:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Device must be in pending_review status"
        )
    
    if not review_data.comment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Rejection comment is required"
        )
    
    # Update status
    device.status = DeviceStatus.REJECTED
    device.reviewed_by = current_user.id
    from datetime import datetime
    device.reviewed_at = datetime.utcnow()
    
    # Update current version status
    current_version = db.query(DeviceVersion).filter(
        DeviceVersion.device_id == device_id,
        DeviceVersion.version_number == device.current_version
    ).first()
    
    if current_version:
        current_version.status = DeviceStatus.REJECTED
        current_version.reviewed_by = current_user.id
        current_version.reviewed_at = datetime.utcnow()
        current_version.review_comment = review_data.comment
    
    db.commit()
    db.refresh(device)
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="reject_device",
        resource_type="device",
        resource_id=device.id,
        details=f"Rejection comment: {review_data.comment}",
        ip_address=None,
    )
    
    return device

