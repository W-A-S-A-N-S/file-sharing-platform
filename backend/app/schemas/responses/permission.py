from pydantic import BaseModel, ConfigDict
from datetime import datetime
from app.models.file_permission import PermissionType


class PermissionResponse(BaseModel):
    """File permission response"""
    id: int
    file_id: int
    user_id: int
    permission: PermissionType
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
