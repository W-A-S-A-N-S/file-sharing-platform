import os
import time
import mimetypes
from pathlib import Path
from fastapi import UploadFile, HTTPException, status
from app.models.file import FileType
from app.config import settings


# Blocked file extensions for security
BLOCKED_EXTENSIONS = {
    '.exe', '.bat', '.cmd', '.com', '.pif', '.scr', '.vbs', '.js',
    '.jar', '.msi', '.app', '.deb', '.rpm', '.dmg', '.pkg',
    '.sh', '.bash', '.zsh', '.fish', '.ps1', '.psm1'
}

# File type mappings
FILE_TYPE_MAP = {
    'image': {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.svg', '.ico'},
    'video': {'.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm', '.m4v', '.mpg', '.mpeg'},
    'audio': {'.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a', '.opus'},
    'document': {'.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.txt', '.rtf', '.odt', '.ods', '.odp'},
}


def get_file_type(mime_type: str, extension: str) -> FileType:
    """Determine file type from MIME type and extension"""
    ext_lower = extension.lower()

    for file_type, extensions in FILE_TYPE_MAP.items():
        if ext_lower in extensions:
            return FileType(file_type)

    return FileType.OTHER


def validate_file(file: UploadFile) -> None:
    """Validate uploaded file"""
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required"
        )

    # Check file extension
    extension = Path(file.filename).suffix.lower()

    if extension in BLOCKED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type {extension} is not allowed for security reasons"
        )


async def validate_file_size(file: UploadFile) -> int:
    """Validate file size and return size in bytes"""
    content = await file.read()
    file_size = len(content)

    if file_size > settings.max_file_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File size ({file_size} bytes) exceeds maximum allowed size ({settings.max_file_size} bytes)"
        )

    # Reset file pointer
    await file.seek(0)
    return file_size


def generate_unique_filename(original_filename: str) -> str:
    """Generate unique filename to avoid conflicts"""
    name = Path(original_filename).stem
    extension = Path(original_filename).suffix
    timestamp = int(time.time() * 1000)  # milliseconds

    # Sanitize filename
    safe_name = "".join(c for c in name if c.isalnum() or c in ('-', '_'))
    if not safe_name:
        safe_name = "file"

    return f"{safe_name}_{timestamp}{extension}"


def ensure_upload_dir():
    """Ensure upload directory exists"""
    upload_path = Path(settings.upload_dir)
    upload_path.mkdir(parents=True, exist_ok=True)
    return upload_path


async def save_upload_file(file: UploadFile, filename: str) -> str:
    """Save uploaded file and return file path"""
    upload_path = ensure_upload_dir()
    file_path = upload_path / filename

    # Save file in chunks
    with open(file_path, "wb") as f:
        while chunk := await file.read(8192):  # 8KB chunks
            f.write(chunk)

    return str(file_path)


def delete_file(file_path: str) -> None:
    """Delete file from filesystem"""
    try:
        path = Path(file_path)
        if path.exists():
            path.unlink()
    except Exception as e:
        print(f"[ERROR] Failed to delete file {file_path}: {e}")
