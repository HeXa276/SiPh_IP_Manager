from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from pathlib import Path
import os
from app.core.database import get_db
from app.core.security import (
    get_current_user,
    require_device_owner_or_leader,
)
from app.models.user import User
from app.models.device import Device, DeviceVersion, DeviceFile, DeviceStatus
from app.schemas.device import DeviceFileResponse
from app.services.file_service import file_storage_service
from app.utils import (
    get_device_file_path,
    get_file_mime_type,
    validate_file_extension,
    log_activity,
)
from app.core.config import settings

router = APIRouter(prefix="/devices/{device_id}/versions/{version_number}/files", tags=["device-files"])

# Allowed file extensions
ALLOWED_EXTENSIONS = {
    "gds_blackbox": [".gds", ".gds2"],
    "gds_whitebox": [".gds", ".gds2"],
    "documentation": [".pdf", ".doc", ".docx", ".txt", ".md"],
    "other": [".zip", ".json", ".txt"],
}


@router.get("", response_model=List[DeviceFileResponse])
async def list_device_files(
    device_id: int,
    version_number: str,
    file_type: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get list of files for a device version"""
    # Check if device and version exist
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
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
    
    # Build query
    query = db.query(DeviceFile).filter(
        DeviceFile.device_version_id == version.id
    )
    
    # Filter by file type if provided
    if file_type:
        query = query.filter(DeviceFile.file_type == file_type)
    
    # Filter white-box files based on permissions
    files = query.all()
    
    # Filter out white-box files if user doesn't have permission
    result_files = []
    for file in files:
        if file.file_type == "gds_whitebox":
            # Only allow access if:
            # 1. User is device owner
            # 2. User is team leader
            # 3. User has approved ticket for white-box access
            if (
                device.owner_id == current_user.id
                or current_user.role == "team_leader"
                or _has_whitebox_access(db, current_user.id, device_id)
            ):
                result_files.append(file)
        else:
            # Black-box and other files are accessible to all authenticated users
            result_files.append(file)
    
    return result_files


@router.post("", response_model=DeviceFileResponse, status_code=status.HTTP_201_CREATED)
async def upload_device_file(
    device_id: int,
    version_number: str,
    file_type: str = Query(..., description="File type: gds_blackbox, gds_whitebox, documentation, other"),
    file: UploadFile = File(...),
    current_user: User = Depends(require_device_owner_or_leader),
    db: Session = Depends(get_db),
):
    """Upload a file for a device version"""
    # Validate file type
    if file_type not in ["gds_blackbox", "gds_whitebox", "documentation", "other"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Must be one of: gds_blackbox, gds_whitebox, documentation, other"
        )
    
    # Check if device and version exist
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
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
    
    # Check permissions: only owner or team leader can upload
    if device.owner_id != current_user.id and current_user.role != "team_leader":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only device owner or team leader can upload files"
        )
    
    # Validate file extension
    if not validate_file_extension(file.filename, ALLOWED_EXTENSIONS.get(file_type, [])):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file extension for file type {file_type}"
        )
    
    # Read file content
    file_content = await file.read()
    file_size = len(file_content)
    
    # Validate file size
    is_valid, error_msg = file_storage_service.validate_file_size(file_size)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )
    
    # Save file
    file_path = file_storage_service.save_file(
        device_id=device_id,
        version=version_number,
        file_type=file_type,
        filename=file.filename,
        file_content=file_content,
    )
    
    # Get MIME type
    mime_type = get_file_mime_type(file.filename)
    
    # Create database record
    device_file = DeviceFile(
        device_version_id=version.id,
        file_type=file_type,
        file_name=file.filename,
        file_path=str(file_path),
        file_size=file_size,
        mime_type=mime_type,
        uploader_id=current_user.id,
        is_public=(file_type == "gds_blackbox"),  # Black-box files are public
    )
    
    db.add(device_file)
    db.commit()
    db.refresh(device_file)
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="upload_file",
        resource_type="device_file",
        resource_id=device_file.id,
        details=f"File: {file.filename}, Type: {file_type}",
        ip_address=None,
    )
    
    return device_file


@router.get("/{file_id}/download")
async def download_device_file(
    device_id: int,
    version_number: str,
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Download a device file"""
    # Get file record
    device_file = db.query(DeviceFile).filter(DeviceFile.id == file_id).first()
    
    if not device_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Verify file belongs to the device version
    version = (
        db.query(DeviceVersion)
        .filter(
            DeviceVersion.device_id == device_id,
            DeviceVersion.version_number == version_number,
            DeviceVersion.id == device_file.device_version_id
        )
        .first()
    )
    
    if not version:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File does not belong to this device version"
        )
    
    # Check permissions for white-box files
    device = db.query(Device).filter(Device.id == device_id).first()
    if device_file.file_type == "gds_whitebox":
        if (
            device.owner_id != current_user.id
            and current_user.role != "team_leader"
            and not _has_whitebox_access(db, current_user.id, device_id)
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied. White-box files require approval via ticket."
            )
    
    # Check if file exists
    file_path = Path(device_file.file_path)
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found on disk"
        )
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="download_file",
        resource_type="device_file",
        resource_id=device_file.id,
        details=f"File: {device_file.file_name}",
        ip_address=None,
    )
    
    # Return file
    return FileResponse(
        path=str(file_path),
        filename=device_file.file_name,
        media_type=device_file.mime_type or "application/octet-stream",
    )


@router.delete("/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_device_file(
    device_id: int,
    version_number: str,
    file_id: int,
    current_user: User = Depends(require_device_owner_or_leader),
    db: Session = Depends(get_db),
):
    """Delete a device file"""
    # Get file record
    device_file = db.query(DeviceFile).filter(DeviceFile.id == file_id).first()
    
    if not device_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Verify file belongs to the device version
    version = (
        db.query(DeviceVersion)
        .filter(
            DeviceVersion.device_id == device_id,
            DeviceVersion.version_number == version_number,
            DeviceVersion.id == device_file.device_version_id
        )
        .first()
    )
    
    if not version:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File does not belong to this device version"
        )
    
    # Check permissions: only owner or team leader can delete
    device = db.query(Device).filter(Device.id == device_id).first()
    if device.owner_id != current_user.id and current_user.role != "team_leader":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only device owner or team leader can delete files"
        )
    
    # Delete file from disk
    file_path = Path(device_file.file_path)
    if file_path.exists():
        file_path.unlink()
    
    # Delete database record
    db.delete(device_file)
    db.commit()
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="delete_file",
        resource_type="device_file",
        resource_id=file_id,
        details=f"File: {device_file.file_name}",
        ip_address=None,
    )
    
    return None


def _has_whitebox_access(db: Session, user_id: int, device_id: int) -> bool:
    """Check if user has white-box access via approved ticket"""
    from app.models.ticket import Ticket, TicketStatus, TicketType
    
    ticket = (
        db.query(Ticket)
        .filter(
            Ticket.device_id == device_id,
            Ticket.requester_id == user_id,
            Ticket.ticket_type == TicketType.WHITEBOX_ACCESS,
            Ticket.status == TicketStatus.APPROVED
        )
        .first()
    )
    
    return ticket is not None

