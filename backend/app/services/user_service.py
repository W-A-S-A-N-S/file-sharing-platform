from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status
from app.models import User, RefreshToken
from app.schemas.requests import UserCreate, UserLogin
from app.schemas.responses import UserResponse, TokenResponse
from app.auth import hash_password, verify_password, create_access_token


async def create_user(db: AsyncSession, user_data: UserCreate) -> UserResponse:
    """Create a new user"""
    # Check if user already exists
    stmt = select(User).where(User.email == user_data.email)
    result = await db.execute(stmt)
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create new user
    hashed_pw = hash_password(user_data.password)
    new_user = User(
        email=user_data.email,
        hashed_password=hashed_pw,
        name=user_data.name
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return UserResponse.model_validate(new_user)


async def authenticate_user(db: AsyncSession, login_data: UserLogin) -> TokenResponse:
    """Authenticate user and return JWT token"""
    # Find user by email
    stmt = select(User).where(User.email == login_data.email)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    # Verify credentials
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    # Create access token (sub must be string)
    access_token = create_access_token(data={"sub": str(user.id)})

    # Create refresh token
    refresh_token_str = RefreshToken.generate_token()
    refresh_token = RefreshToken(
        token=refresh_token_str,
        user_id=user.id,
        expires_at=RefreshToken.create_expiration(days=30)
    )
    db.add(refresh_token)
    await db.commit()

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token_str,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )


async def refresh_access_token(db: AsyncSession, refresh_token: str) -> TokenResponse:
    """Refresh access token using refresh token"""
    # Find refresh token in database
    stmt = select(RefreshToken).where(RefreshToken.token == refresh_token)
    result = await db.execute(stmt)
    token_obj = result.scalar_one_or_none()

    if not token_obj:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    # Check if token is valid
    if not token_obj.is_valid():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired or revoked"
        )

    # Get user
    user = await get_user_by_id(db, token_obj.user_id)

    # Create new access token
    access_token = create_access_token(data={"sub": str(user.id)})

    # Optionally create new refresh token (rotation strategy)
    # Revoke old token
    token_obj.is_revoked = True

    # Create new refresh token
    new_refresh_token_str = RefreshToken.generate_token()
    new_refresh_token = RefreshToken(
        token=new_refresh_token_str,
        user_id=user.id,
        expires_at=RefreshToken.create_expiration(days=30)
    )
    db.add(new_refresh_token)
    await db.commit()

    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token_str,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )


async def get_user_by_id(db: AsyncSession, user_id: int) -> User:
    """Get user by ID"""
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user
