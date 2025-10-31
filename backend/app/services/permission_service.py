from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from fastapi import HTTPException, status
from app.models import File, User, FilePermission, PermissionType
from app.schemas.requests import PermissionCreate, PermissionUpdate
from app.schemas.responses import PermissionResponse


async def add_permission(
    db: AsyncSession,
    file_id: int,
    permission_data: PermissionCreate,
    current_user: User
) -> PermissionResponse:
    """Add permission to a file"""
    # Get file
    stmt = select(File).where(File.id == file_id)
    result = await db.execute(stmt)
    file = result.scalar_one_or_none()

    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    # Only owner can add permissions
    if file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only file owner can add permissions"
        )

    # Find user by email
    user_stmt = select(User).where(User.email == permission_data.user_email)
    user_result = await db.execute(user_stmt)
    target_user = user_result.scalar_one_or_none()

    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with email {permission_data.user_email} not found"
        )

    # Cannot add permission to owner
    if target_user.id == file.owner_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot add permission to file owner"
        )

    # Check if permission already exists
    existing_stmt = select(FilePermission).where(
        and_(
            FilePermission.file_id == file_id,
            FilePermission.user_id == target_user.id
        )
    )
    existing_result = await db.execute(existing_stmt)
    existing_permission = existing_result.scalar_one_or_none()

    if existing_permission:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Permission already exists for this user"
        )

    # Create permission
    new_permission = FilePermission(
        file_id=file_id,
        user_id=target_user.id,
        permission=permission_data.permission
    )

    db.add(new_permission)
    await db.commit()
    await db.refresh(new_permission)

    return PermissionResponse.model_validate(new_permission)


async def get_file_permissions(
    db: AsyncSession,
    file_id: int,
    current_user: User
) -> list[PermissionResponse]:
    """Get all permissions for a file"""
    # Get file
    stmt = select(File).where(File.id == file_id)
    result = await db.execute(stmt)
    file = result.scalar_one_or_none()

    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    # Only owner can view permissions
    if file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only file owner can view permissions"
        )

    # Get permissions
    perm_stmt = select(FilePermission).where(FilePermission.file_id == file_id)
    perm_result = await db.execute(perm_stmt)
    permissions = perm_result.scalars().all()

    return [PermissionResponse.model_validate(p) for p in permissions]


async def update_permission(
    db: AsyncSession,
    permission_id: int,
    permission_update: PermissionUpdate,
    current_user: User
) -> PermissionResponse:
    """Update permission"""
    # Get permission
    stmt = select(FilePermission).where(FilePermission.id == permission_id)
    result = await db.execute(stmt)
    permission = result.scalar_one_or_none()

    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )

    # Get file
    file_stmt = select(File).where(File.id == permission.file_id)
    file_result = await db.execute(file_stmt)
    file = file_result.scalar_one_or_none()

    # Only owner can update permissions
    if not file or file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only file owner can update permissions"
        )

    # Update permission
    permission.permission = permission_update.permission

    await db.commit()
    await db.refresh(permission)

    return PermissionResponse.model_validate(permission)


async def delete_permission(
    db: AsyncSession,
    permission_id: int,
    current_user: User
) -> None:
    """Delete permission"""
    # Get permission
    stmt = select(FilePermission).where(FilePermission.id == permission_id)
    result = await db.execute(stmt)
    permission = result.scalar_one_or_none()

    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )

    # Get file
    file_stmt = select(File).where(File.id == permission.file_id)
    file_result = await db.execute(file_stmt)
    file = file_result.scalar_one_or_none()

    # Only owner can delete permissions
    if not file or file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only file owner can delete permissions"
        )

    # Delete permission
    await db.delete(permission)
    await db.commit()


async def check_write_permission(
    db: AsyncSession,
    file_id: int,
    user_id: int
) -> bool:
    """Check if user has write permission on file"""
    # Get file
    stmt = select(File).where(File.id == file_id)
    result = await db.execute(stmt)
    file = result.scalar_one_or_none()

    if not file:
        return False

    # Owner always has write permission
    if file.owner_id == user_id:
        return True

    # Check permission
    perm_stmt = select(FilePermission).where(
        and_(
            FilePermission.file_id == file_id,
            FilePermission.user_id == user_id,
            FilePermission.permission == PermissionType.WRITE
        )
    )
    perm_result = await db.execute(perm_stmt)
    permission = perm_result.scalar_one_or_none()

    return permission is not None
