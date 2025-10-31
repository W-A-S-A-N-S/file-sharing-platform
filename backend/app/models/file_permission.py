from sqlalchemy import Integer, ForeignKey, DateTime, Enum as SQLEnum, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from app.database import Base
import enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.file import File
    from app.models.user import User


class PermissionType(str, enum.Enum):
    READ = "read"  # 읽기 전용
    WRITE = "write"  # 읽기 + 쓰기


class FilePermission(Base):
    __tablename__ = "file_permissions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("files.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    permission: Mapped[PermissionType] = mapped_column(SQLEnum(PermissionType), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    file: Mapped["File"] = relationship("File", back_populates="permissions")
    user: Mapped["User"] = relationship("User")

    # 같은 파일에 같은 사용자가 중복 권한을 가질 수 없음
    __table_args__ = (UniqueConstraint("file_id", "user_id", name="uq_file_user"),)
