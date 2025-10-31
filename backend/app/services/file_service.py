from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_
from fastapi import HTTPException, status, UploadFile
from pathlib import Path
from app.models import File, User, FilePermission
from app.schemas.responses import FileResponse, FileListResponse
from app.schemas.requests import FileUpdate
from app.services import file_utils


async def upload_file(
    db: AsyncSession,
    file: UploadFile,
    current_user: User
) -> FileResponse:
    """Upload a new file"""
    # Validate file
    file_utils.validate_file(file)
    file_size = await file_utils.validate_file_size(file)

    # Generate unique filename
    unique_filename = file_utils.generate_unique_filename(file.filename)

    # Determine file type and MIME type
    extension = Path(file.filename).suffix
    mime_type = file.content_type or "application/octet-stream"
    file_type = file_utils.get_file_type(mime_type, extension)

    # Save file
    file_path = await file_utils.save_upload_file(file, unique_filename)

    # Create database record
    new_file = File(
        filename=unique_filename,
        original_filename=file.filename,
        file_path=file_path,
        file_size=file_size,
        file_type=file_type,
        mime_type=mime_type,
        is_public=False,
        owner_id=current_user.id
    )

    db.add(new_file)
    await db.commit()
    await db.refresh(new_file)

    return FileResponse.model_validate(new_file)


async def get_file_by_id(
    db: AsyncSession,
    file_id: int,
    current_user: User
) -> File:
    """Get file by ID with permission check"""
    stmt = select(File).where(File.id == file_id)
    result = await db.execute(stmt)
    file = result.scalar_one_or_none()

    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    # Check permissions
    if not await check_file_access(db, file, current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to access this file"
        )

    return file


async def check_file_access(
    db: AsyncSession,
    file: File,
    user: User
) -> bool:
    """Check if user has access to file"""
    # Owner has access
    if file.owner_id == user.id:
        return True

    # Public files are accessible
    if file.is_public:
        return True

    # Check if user has explicit permission
    stmt = select(FilePermission).where(
        and_(
            FilePermission.file_id == file.id,
            FilePermission.user_id == user.id
        )
    )
    result = await db.execute(stmt)
    permission = result.scalar_one_or_none()

    return permission is not None


async def get_user_files(
    db: AsyncSession,
    current_user: User,
    limit: int = 20,
    offset: int = 0
) -> FileListResponse:
    """Get files owned by or shared with user"""
    # Get files owned by user or shared with user
    stmt = select(File).where(
        or_(
            File.owner_id == current_user.id,
            File.id.in_(
                select(FilePermission.file_id).where(
                    FilePermission.user_id == current_user.id
                )
            )
        )
    ).order_by(File.created_at.desc()).limit(limit).offset(offset)

    result = await db.execute(stmt)
    files = result.scalars().all()

    # Get total count
    count_stmt = select(File).where(
        or_(
            File.owner_id == current_user.id,
            File.id.in_(
                select(FilePermission.file_id).where(
                    FilePermission.user_id == current_user.id
                )
            )
        )
    )
    count_result = await db.execute(count_stmt)
    total = len(count_result.scalars().all())

    return FileListResponse(
        files=[FileResponse.model_validate(f) for f in files],
        total=total,
        limit=limit,
        offset=offset
    )


async def update_file(
    db: AsyncSession,
    file_id: int,
    file_update: FileUpdate,
    current_user: User
) -> FileResponse:
    """Update file metadata"""
    file = await get_file_by_id(db, file_id, current_user)

    # Only owner can update
    if file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only file owner can update file"
        )

    # Update fields
    if file_update.is_public is not None:
        file.is_public = file_update.is_public

    if file_update.original_filename is not None:
        file.original_filename = file_update.original_filename

    await db.commit()
    await db.refresh(file)

    return FileResponse.model_validate(file)


async def delete_file(
    db: AsyncSession,
    file_id: int,
    current_user: User
) -> None:
    """Delete file"""
    file = await get_file_by_id(db, file_id, current_user)

    # Only owner can delete
    if file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only file owner can delete file"
        )

    # Delete from filesystem
    file_utils.delete_file(file.file_path)

    # Delete from database
    await db.delete(file)
    await db.commit()


async def search_files(
    db: AsyncSession,
    query: str,
    current_user: User,
    limit: int = 20,
    offset: int = 0
) -> FileListResponse:
    """Search files by filename"""
    search_pattern = f"%{query}%"

    stmt = select(File).where(
        and_(
            or_(
                File.owner_id == current_user.id,
                File.id.in_(
                    select(FilePermission.file_id).where(
                        FilePermission.user_id == current_user.id
                    )
                ),
                File.is_public == True
            ),
            File.original_filename.ilike(search_pattern)
        )
    ).order_by(File.created_at.desc()).limit(limit).offset(offset)

    result = await db.execute(stmt)
    files = result.scalars().all()

    # Get total count
    count_stmt = select(File).where(
        and_(
            or_(
                File.owner_id == current_user.id,
                File.id.in_(
                    select(FilePermission.file_id).where(
                        FilePermission.user_id == current_user.id
                    )
                ),
                File.is_public == True
            ),
            File.original_filename.ilike(search_pattern)
        )
    )
    count_result = await db.execute(count_stmt)
    total = len(count_result.scalars().all())

    return FileListResponse(
        files=[FileResponse.model_validate(f) for f in files],
        total=total,
        limit=limit,
        offset=offset
    )
