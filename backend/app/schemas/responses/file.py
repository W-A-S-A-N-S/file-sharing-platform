from pydantic import BaseModel, ConfigDict
from datetime import datetime
from app.models.file import FileType
from typing import Optional


class FileResponse(BaseModel):
    """File response"""
    id: int
    filename: str
    original_filename: str
    file_size: int
    file_type: FileType
    mime_type: str
    is_public: bool
    owner_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FileListResponse(BaseModel):
    """File list response with pagination"""
    files: list[FileResponse]
    total: int
    limit: int
    offset: int
