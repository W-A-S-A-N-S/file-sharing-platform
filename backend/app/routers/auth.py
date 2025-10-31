from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from app.database import get_db
from app.schemas.requests import UserCreate, UserLogin
from app.schemas.responses import UserResponse, TokenResponse
from app.services import user_service
from app.auth import get_current_user
from app.models import User


class RefreshTokenRequest(BaseModel):
    refresh_token: str

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register new user",
    description="""
    Register a new user account.

    - **email**: Valid email address (must be unique)
    - **password**: Minimum 8 characters, must contain uppercase, lowercase, and digit
    - **name**: User's display name (2-100 characters)
    """
)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """Register a new user"""
    return await user_service.create_user(db, user_data)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login user",
    description="""
    Authenticate user and receive JWT access token.

    Returns:
        - access_token: JWT token for authentication
        - token_type: "bearer"
        - user: User information
    """
)
async def login(
    login_data: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    """Login and get access token"""
    return await user_service.authenticate_user(db, login_data)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token",
    description="""
    Refresh access token using refresh token.

    Returns new access token and refresh token (token rotation).
    Old refresh token will be revoked.
    """
)
async def refresh_token(
    token_data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """Refresh access token"""
    return await user_service.refresh_access_token(db, token_data.refresh_token)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user",
    description="Get information about the currently authenticated user"
)
async def get_me(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return UserResponse.model_validate(current_user)
