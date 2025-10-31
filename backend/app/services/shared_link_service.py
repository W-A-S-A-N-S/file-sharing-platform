from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from fastapi import HTTPException, status
from datetime import datetime, timezone
from app.models import File, User, SharedLink
from app.schemas.requests import SharedLinkCreate
from app.schemas.responses import SharedLinkResponse, FileResponse


async def create_shared_link(
    db: AsyncSession,
    file_id: int,
    link_data: SharedLinkCreate,
    current_user: User
) -> SharedLinkResponse:
    """Create shared link for file"""
    # Get file
    stmt = select(File).where(File.id == file_id)
    result = await db.execute(stmt)
    file = result.scalar_one_or_none()

    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    # Only owner can create shared links
    if file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only file owner can create shared links"
        )

    # Generate unique token
    token = SharedLink.generate_token()

    # Create shared link
    shared_link = SharedLink(
        file_id=file_id,
        token=token,
        is_active=True,
        expires_at=link_data.expires_at
    )

    db.add(shared_link)
    await db.commit()
    await db.refresh(shared_link)

    return SharedLinkResponse.model_validate(shared_link)


async def get_file_shared_links(
    db: AsyncSession,
    file_id: int,
    current_user: User
) -> list[SharedLinkResponse]:
    """Get all shared links for a file"""
    # Get file
    stmt = select(File).where(File.id == file_id)
    result = await db.execute(stmt)
    file = result.scalar_one_or_none()

    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    # Only owner can view shared links
    if file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only file owner can view shared links"
        )

    # Get shared links
    links_stmt = select(SharedLink).where(SharedLink.file_id == file_id)
    links_result = await db.execute(links_stmt)
    links = links_result.scalars().all()

    return [SharedLinkResponse.model_validate(link) for link in links]


async def get_file_by_shared_link(
    db: AsyncSession,
    token: str
) -> FileResponse:
    """Get file by shared link token (no authentication required)"""
    # Get shared link
    stmt = select(SharedLink).where(SharedLink.token == token)
    result = await db.execute(stmt)
    shared_link = result.scalar_one_or_none()

    if not shared_link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shared link not found"
        )

    # Check if link is active
    if not shared_link.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Shared link is inactive"
        )

    # Check if link is expired
    if shared_link.expires_at:
        if datetime.now(timezone.utc) > shared_link.expires_at.replace(tzinfo=timezone.utc):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Shared link has expired"
            )

    # Get file
    file_stmt = select(File).where(File.id == shared_link.file_id)
    file_result = await db.execute(file_stmt)
    file = file_result.scalar_one_or_none()

    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    return FileResponse.model_validate(file)


async def deactivate_shared_link(
    db: AsyncSession,
    link_id: int,
    current_user: User
) -> None:
    """Deactivate shared link"""
    # Get shared link
    stmt = select(SharedLink).where(SharedLink.id == link_id)
    result = await db.execute(stmt)
    shared_link = result.scalar_one_or_none()

    if not shared_link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shared link not found"
        )

    # Get file
    file_stmt = select(File).where(File.id == shared_link.file_id)
    file_result = await db.execute(file_stmt)
    file = file_result.scalar_one_or_none()

    # Only owner can deactivate shared links
    if not file or file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only file owner can deactivate shared links"
        )

    # Deactivate link
    shared_link.is_active = False
    await db.commit()


async def delete_shared_link(
    db: AsyncSession,
    link_id: int,
    current_user: User
) -> None:
    """Delete shared link"""
    # Get shared link
    stmt = select(SharedLink).where(SharedLink.id == link_id)
    result = await db.execute(stmt)
    shared_link = result.scalar_one_or_none()

    if not shared_link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shared link not found"
        )

    # Get file
    file_stmt = select(File).where(File.id == shared_link.file_id)
    file_result = await db.execute(file_stmt)
    file = file_result.scalar_one_or_none()

    # Only owner can delete shared links
    if not file or file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only file owner can delete shared links"
        )

    # Delete link
    await db.delete(shared_link)
    await db.commit()
