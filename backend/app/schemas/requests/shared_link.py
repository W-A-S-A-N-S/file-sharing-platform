from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class SharedLinkCreate(BaseModel):
    """Create shared link request"""
    expires_at: Optional[datetime] = Field(
        None,
        description="Link expiration time. None = never expires"
    )
