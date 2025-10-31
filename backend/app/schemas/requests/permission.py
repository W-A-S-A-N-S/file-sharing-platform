from pydantic import BaseModel, EmailStr
from app.models.file_permission import PermissionType


class PermissionCreate(BaseModel):
    """Create file permission request"""
    user_email: EmailStr
    permission: PermissionType


class PermissionUpdate(BaseModel):
    """Update file permission request"""
    permission: PermissionType
