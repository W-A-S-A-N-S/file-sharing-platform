from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.auth import get_current_user
from app.models import User
from app.schemas.requests import PermissionCreate, PermissionUpdate
from app.schemas.responses import PermissionResponse
from app.services import permission_service

router = APIRouter(prefix="/files/{file_id}/permissions", tags=["Permissions"])


@router.post(
    "",
    response_model=PermissionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add file permission",
    description="""
    Add permission to a file (owner only).

    - **user_email**: Email of user to grant permission
    - **permission**: "read" (view only) or "write" (view and edit)
    """
)
async def add_permission(
    file_id: int,
    permission_data: PermissionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Add permission to file"""
    return await permission_service.add_permission(db, file_id, permission_data, current_user)


@router.get(
    "",
    response_model=list[PermissionResponse],
    summary="Get file permissions",
    description="Get all permissions for a file (owner only)"
)
async def get_permissions(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get file permissions"""
    return await permission_service.get_file_permissions(db, file_id, current_user)


@router.patch(
    "/{permission_id}",
    response_model=PermissionResponse,
    summary="Update permission",
    description="Update permission level (owner only)"
)
async def update_permission(
    file_id: int,
    permission_id: int,
    permission_update: PermissionUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update permission"""
    return await permission_service.update_permission(db, permission_id, permission_update, current_user)


@router.delete(
    "/{permission_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete permission",
    description="Remove permission from file (owner only)"
)
async def delete_permission(
    file_id: int,
    permission_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete permission"""
    await permission_service.delete_permission(db, permission_id, current_user)
