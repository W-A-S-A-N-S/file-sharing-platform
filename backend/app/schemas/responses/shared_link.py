from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class SharedLinkResponse(BaseModel):
    """Shared link response"""
    id: int
    file_id: int
    token: str
    is_active: bool
    created_at: datetime
    expires_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)
