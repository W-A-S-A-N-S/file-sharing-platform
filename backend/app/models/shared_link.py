from sqlalchemy import String, Integer, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from app.database import Base
import secrets
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.file import File


class SharedLink(Base):
    __tablename__ = "shared_links"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("files.id"), nullable=False)
    token: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)  # None = 무제한

    # Relationships
    file: Mapped["File"] = relationship("File", back_populates="shared_links")

    @staticmethod
    def generate_token() -> str:
        """고유한 공유 링크 토큰 생성"""
        return secrets.token_urlsafe(32)
