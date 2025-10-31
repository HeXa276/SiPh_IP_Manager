from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.security import (
    get_current_user,
    require_device_owner_or_leader,
)
from app.models.user import User
from app.models.device import Device, DeviceVersion, DeviceStatus
from app.schemas.device import (
    DeviceVersionCreate,
    DeviceVersionUpdate,
    DeviceVersionResponse,
    DeviceSubmitReview,
)
from app.utils import log_activity

router = APIRouter(prefix="/devices/{device_id}/versions", tags=["device-versions"])


@router.get("", response_model=List[DeviceVersionResponse])
async def list_device_versions(
    device_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get list of versions for a device"""
    # Check if device exists
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # Get versions
    versions = (
        db.query(DeviceVersion)
        .filter(DeviceVersion.device_id == device_id)
        .order_by(DeviceVersion.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    
    return versions


@router.get("/{version_number}", response_model=DeviceVersionResponse)
async def get_device_version(
    device_id: int,
    version_number: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get device version details"""
    version = (
        db.query(DeviceVersion)
        .filter(
            DeviceVersion.device_id == device_id,
            DeviceVersion.version_number == version_number
        )
        .first()
    )
    
    if not version:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device version not found"
        )
    
    return version


@router.post("", response_model=DeviceVersionResponse, status_code=status.HTTP_201_CREATED)
async def create_device_version(
    device_id: int,
    version_data: DeviceVersionCreate,
    current_user: User = Depends(require_device_owner_or_leader),
    db: Session = Depends(get_db),
):
    """Create a new device version"""
    # Check if device exists
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # Check permissions: only owner or team leader can create versions
    if device.owner_id != current_user.id and current_user.role != "team_leader":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only device owner or team leader can create versions"
        )
    
    # Check if version already exists
    existing_version = (
        db.query(DeviceVersion)
        .filter(
            DeviceVersion.device_id == device_id,
            DeviceVersion.version_number == version_data.version_number
        )
        .first()
    )
    
    if existing_version:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Version {version_data.version_number} already exists for this device"
        )
    
    # Only allow creating new version if current version is approved or rejected
    if device.status not in [DeviceStatus.APPROVED, DeviceStatus.REJECTED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only create new version when current version is approved or rejected"
        )
    
    # Create new version
    device_version = DeviceVersion(
        device_id=device_id,
        version_number=version_data.version_number,
        changelog=version_data.changelog,
        created_by=current_user.id,
        status=DeviceStatus.DRAFT,
    )
    
    db.add(device_version)
    db.commit()
    db.refresh(device_version)
    
    # Update device current version
    device.current_version = version_data.version_number
    device.status = DeviceStatus.DRAFT
    db.commit()
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="create_device_version",
        resource_type="device_version",
        resource_id=device_version.id,
        details=f"Version: {version_data.version_number}",
        ip_address=None,
    )
    
    return device_version


@router.put("/{version_number}", response_model=DeviceVersionResponse)
async def update_device_version(
    device_id: int,
    version_number: str,
    version_data: DeviceVersionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update device version information"""
    version = (
        db.query(DeviceVersion)
        .filter(
            DeviceVersion.device_id == device_id,
            DeviceVersion.version_number == version_number
        )
        .first()
    )
    
    if not version:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device version not found"
        )
    
    # Check permissions
    device = db.query(Device).filter(Device.id == device_id).first()
    if device.owner_id != current_user.id and current_user.role != "team_leader":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only device owner or team leader can update version"
        )
    
    # Only allow update if version is in draft or rejected status
    if version.status not in [DeviceStatus.DRAFT, DeviceStatus.REJECTED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only update versions in draft or rejected status"
        )
    
    # Update fields
    if version_data.changelog is not None:
        version.changelog = version_data.changelog
    
    db.commit()
    db.refresh(version)
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="update_device_version",
        resource_type="device_version",
        resource_id=version.id,
        ip_address=None,
    )
    
    return version


@router.post("/{version_number}/submit-review", response_model=DeviceVersionResponse)
async def submit_version_for_review(
    device_id: int,
    version_number: str,
    review_data: DeviceSubmitReview,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Submit device version for review"""
    version = (
        db.query(DeviceVersion)
        .filter(
            DeviceVersion.device_id == device_id,
            DeviceVersion.version_number == version_number
        )
        .first()
    )
    
    if not version:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device version not found"
        )
    
    # Check permissions
    device = db.query(Device).filter(Device.id == device_id).first()
    if device.owner_id != current_user.id and current_user.role != "team_leader":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only device owner or team leader can submit for review"
        )
    
    # Only allow submission if version is in draft status
    if version.status != DeviceStatus.DRAFT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Version must be in draft status to submit for review"
        )
    
    # Update status
    version.status = DeviceStatus.PENDING_REVIEW
    
    # Update device status if this is the current version
    device = db.query(Device).filter(Device.id == device_id).first()
    if device.current_version == version_number:
        device.status = DeviceStatus.PENDING_REVIEW
    
    db.commit()
    db.refresh(version)
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="submit_version_review",
        resource_type="device_version",
        resource_id=version.id,
        details=f"Review comment: {review_data.comment}" if review_data.comment else None,
        ip_address=None,
    )
    
    return version

