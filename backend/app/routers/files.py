from fastapi import APIRouter, Depends, UploadFile, File as FastAPIFile, status, Query
from fastapi.responses import FileResponse as FastAPIFileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from urllib.parse import quote
from app.database import get_db
from app.auth import get_current_user
from app.models import User
from app.schemas.responses import FileResponse, FileListResponse
from app.schemas.requests import FileUpdate
from app.services import file_service

router = APIRouter(prefix="/files", tags=["Files"])


@router.post(
    "/upload",
    response_model=FileResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload file",
    description="""
    Upload a new file.

    - Maximum file size: 500MB
    - Executable files are blocked for security
    - Returns file metadata
    """
)
async def upload_file(
    file: UploadFile = FastAPIFile(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Upload a new file"""
    return await file_service.upload_file(db, file, current_user)


@router.get(
    "/",
    response_model=FileListResponse,
    summary="Get my files",
    description="Get list of files owned by or shared with current user"
)
async def get_my_files(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get files for current user"""
    return await file_service.get_user_files(db, current_user, limit, offset)


@router.get(
    "/search",
    response_model=FileListResponse,
    summary="Search files",
    description="Search files by filename"
)
async def search_files(
    q: str = Query(..., min_length=1, max_length=100),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Search files"""
    return await file_service.search_files(db, q, current_user, limit, offset)


@router.get(
    "/{file_id}",
    response_model=FileResponse,
    summary="Get file info",
    description="Get file metadata by ID"
)
async def get_file_info(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get file information"""
    file = await file_service.get_file_by_id(db, file_id, current_user)
    return FileResponse.model_validate(file)


@router.get(
    "/{file_id}/download",
    response_class=FastAPIFileResponse,
    summary="Download file",
    description="Download file content"
)
async def download_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Download file"""
    file = await file_service.get_file_by_id(db, file_id, current_user)

    return FastAPIFileResponse(
        path=file.file_path,
        media_type=file.mime_type,
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{quote(file.original_filename)}"
        }
    )


@router.patch(
    "/{file_id}",
    response_model=FileResponse,
    summary="Update file",
    description="Update file metadata (owner only)"
)
async def update_file(
    file_id: int,
    file_update: FileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update file metadata"""
    return await file_service.update_file(db, file_id, file_update, current_user)


@router.get(
    "/{file_id}/stream",
    response_class=FastAPIFileResponse,
    summary="Stream file",
    description="""
    Stream file content (for images, videos, audio).

    - Images: Display directly in browser
    - Videos: Play with HTML5 video player
    - Audio: Play with HTML5 audio player

    Sets appropriate headers for inline display in browser.
    """
)
async def stream_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Stream file for inline viewing"""
    file = await file_service.get_file_by_id(db, file_id, current_user)

    return FastAPIFileResponse(
        path=file.file_path,
        media_type=file.mime_type,
        headers={
            "Content-Disposition": f"inline; filename*=UTF-8''{quote(file.original_filename)}"
        }
    )


@router.delete(
    "/{file_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete file",
    description="Delete file (owner only)"
)
async def delete_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete file"""
    await file_service.delete_file(db, file_id, current_user)
