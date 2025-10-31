"""Utility functions for the application"""
import logging
import os
from pathlib import Path
from typing import Optional
from sqlalchemy.orm import Session
from app.core.config import settings

# Configure logging
log_handlers = [logging.StreamHandler()]
if settings.LOG_FILE:
    # Ensure log directory exists
    log_path = Path(settings.LOG_FILE)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_handlers.append(logging.FileHandler(settings.LOG_FILE))

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=log_handlers,
)

logger = logging.getLogger(__name__)


def ensure_directory(path: str) -> Path:
    """Ensure a directory exists, create if it doesn't"""
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def get_device_storage_path(device_id: int, version: str) -> Path:
    """Get storage path for a device version"""
    base_path = Path(settings.STORAGE_PATH) / "devices" / str(device_id) / f"v{version}"
    base_path.mkdir(parents=True, exist_ok=True)
    return base_path


def get_device_file_path(device_id: int, version: str, file_type: str, filename: str) -> Path:
    """Get full file path for a device file"""
    base_path = get_device_storage_path(device_id, version)
    
    if file_type == "gds_blackbox":
        file_dir = base_path / "gds" / "blackbox"
    elif file_type == "gds_whitebox":
        file_dir = base_path / "gds" / "whitebox"
    elif file_type == "documentation":
        file_dir = base_path / "docs"
    else:
        file_dir = base_path / "other"
    
    file_dir.mkdir(parents=True, exist_ok=True)
    return file_dir / filename


def get_file_size(file_path: Path) -> int:
    """Get file size in bytes"""
    return file_path.stat().st_size if file_path.exists() else 0


def validate_file_extension(filename: str, allowed_extensions: list[str]) -> bool:
    """Validate file extension"""
    ext = Path(filename).suffix.lower()
    return ext in allowed_extensions


def get_file_mime_type(filename: str) -> Optional[str]:
    """Get MIME type based on file extension"""
    ext = Path(filename).suffix.lower()
    mime_types = {
        ".gds": "application/octet-stream",
        ".gds2": "application/octet-stream",
        ".pdf": "application/pdf",
        ".doc": "application/msword",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".txt": "text/plain",
        ".md": "text/markdown",
        ".json": "application/json",
        ".zip": "application/zip",
    }
    return mime_types.get(ext, "application/octet-stream")


def log_activity(
    db: Session,
    user_id: Optional[int],
    action_type: str,
    resource_type: str,
    resource_id: Optional[int] = None,
    details: Optional[str] = None,
    ip_address: Optional[str] = None,
):
    """Log user activity"""
    from app.models.ticket import ActivityLog
    
    activity = ActivityLog(
        user_id=user_id,
        action_type=action_type,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details,
        ip_address=ip_address,
    )
    
    db.add(activity)
    db.commit()
    logger.info(f"Activity logged: {action_type} on {resource_type} by user {user_id}")

