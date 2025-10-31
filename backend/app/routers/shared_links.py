from fastapi import APIRouter, Depends, status
from fastapi.responses import FileResponse as FastAPIFileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from urllib.parse import quote
from app.database import get_db
from app.auth import get_current_user
from app.models import User, File
from app.schemas.requests import SharedLinkCreate
from app.schemas.responses import SharedLinkResponse, FileResponse
from app.services import shared_link_service
from sqlalchemy import select

router = APIRouter(tags=["Shared Links"])


@router.post(
    "/files/{file_id}/shared-links",
    response_model=SharedLinkResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create shared link",
    description="""
    Create a shareable link for a file (owner only).

    - **expires_at**: Optional expiration date. If not provided, link never expires.

    Returns a unique token that can be used to access the file without authentication.
    """
)
async def create_shared_link(
    file_id: int,
    link_data: SharedLinkCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create shared link"""
    return await shared_link_service.create_shared_link(db, file_id, link_data, current_user)


@router.get(
    "/files/{file_id}/shared-links",
    response_model=list[SharedLinkResponse],
    summary="Get file shared links",
    description="Get all shared links for a file (owner only)"
)
async def get_shared_links(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get shared links"""
    return await shared_link_service.get_file_shared_links(db, file_id, current_user)


@router.get(
    "/shared/{token}",
    response_model=FileResponse,
    summary="Get file by shared link",
    description="Get file information using shared link token (no authentication required)"
)
async def get_file_by_shared_link(
    token: str,
    db: AsyncSession = Depends(get_db)
):
    """Get file by shared link"""
    return await shared_link_service.get_file_by_shared_link(db, token)


@router.get(
    "/shared/{token}/download",
    response_class=FastAPIFileResponse,
    summary="Download file by shared link",
    description="Download file using shared link token (no authentication required)"
)
async def download_file_by_shared_link(
    token: str,
    db: AsyncSession = Depends(get_db)
):
    """Download file by shared link"""
    file_response = await shared_link_service.get_file_by_shared_link(db, token)

    # Get full file object
    stmt = select(File).where(File.id == file_response.id)
    result = await db.execute(stmt)
    file = result.scalar_one_or_none()

    return FastAPIFileResponse(
        path=file.file_path,
        media_type=file.mime_type,
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{quote(file.original_filename)}"
        }
    )


@router.get(
    "/shared/{token}/stream",
    response_class=FastAPIFileResponse,
    summary="Stream file by shared link",
    description="""
    Stream file using shared link token (no authentication required).

    - Images: Display directly in browser
    - Videos: Play with HTML5 video player
    - Audio: Play with HTML5 audio player
    """
)
async def stream_file_by_shared_link(
    token: str,
    db: AsyncSession = Depends(get_db)
):
    """Stream file by shared link"""
    file_response = await shared_link_service.get_file_by_shared_link(db, token)

    # Get full file object
    stmt = select(File).where(File.id == file_response.id)
    result = await db.execute(stmt)
    file = result.scalar_one_or_none()

    return FastAPIFileResponse(
        path=file.file_path,
        media_type=file.mime_type,
        headers={
            "Content-Disposition": f"inline; filename*=UTF-8''{quote(file.original_filename)}"
        }
    )


@router.patch(
    "/files/{file_id}/shared-links/{link_id}/deactivate",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Deactivate shared link",
    description="Deactivate shared link (owner only)"
)
async def deactivate_shared_link(
    file_id: int,
    link_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Deactivate shared link"""
    await shared_link_service.deactivate_shared_link(db, link_id, current_user)


@router.delete(
    "/files/{file_id}/shared-links/{link_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete shared link",
    description="Delete shared link (owner only)"
)
async def delete_shared_link(
    file_id: int,
    link_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete shared link"""
    await shared_link_service.delete_shared_link(db, link_id, current_user)
