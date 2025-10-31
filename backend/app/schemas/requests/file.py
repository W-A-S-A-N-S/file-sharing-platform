from pydantic import BaseModel, Field
from typing import Optional


class FileUpdate(BaseModel):
    """File update request"""
    is_public: Optional[bool] = None
    original_filename: Optional[str] = Field(None, min_length=1, max_length=255)


class FileSearch(BaseModel):
    """File search request"""
    query: str = Field(min_length=1, max_length=100)
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
