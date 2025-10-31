"""File storage service"""
from pathlib import Path
from typing import Optional
from app.core.config import settings
from app.utils import get_device_file_path, get_file_size, get_file_mime_type


class FileStorageService:
    """Service for managing file storage"""
    
    def __init__(self):
        self.storage_type = settings.STORAGE_TYPE
        self.storage_path = Path(settings.STORAGE_PATH)
        self.max_upload_size = settings.MAX_UPLOAD_SIZE
    
    def save_file(
        self,
        device_id: int,
        version: str,
        file_type: str,
        filename: str,
        file_content: bytes,
    ) -> Path:
        """Save a file to storage"""
        file_path = get_device_file_path(device_id, version, file_type, filename)
        
        # Ensure directory exists
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write file
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        return file_path
    
    def get_file_path(
        self,
        device_id: int,
        version: str,
        file_type: str,
        filename: str,
    ) -> Path:
        """Get the path to a file"""
        return get_device_file_path(device_id, version, file_type, filename)
    
    def file_exists(
        self,
        device_id: int,
        version: str,
        file_type: str,
        filename: str,
    ) -> bool:
        """Check if a file exists"""
        file_path = get_device_file_path(device_id, version, file_type, filename)
        return file_path.exists()
    
    def delete_file(
        self,
        device_id: int,
        version: str,
        file_type: str,
        filename: str,
    ) -> bool:
        """Delete a file"""
        file_path = get_device_file_path(device_id, version, file_type, filename)
        if file_path.exists():
            file_path.unlink()
            return True
        return False
    
    def validate_file_size(self, file_size: int) -> tuple[bool, Optional[str]]:
        """Validate file size"""
        if file_size > self.max_upload_size:
            max_size_mb = self.max_upload_size / (1024 * 1024)
            return False, f"File size exceeds maximum allowed size of {max_size_mb:.2f} MB"
        return True, None


# Global file storage service instance
file_storage_service = FileStorageService()

