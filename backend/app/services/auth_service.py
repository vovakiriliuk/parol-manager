from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_token, hash_password, verify_password
from app.models.enums.status import Status
from app.models.enums.userRole import UserRole
from app.models.user_model import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserMe


async def login_user(db: AsyncSession, data: LoginRequest) -> TokenResponse:
    user = await db.scalar(select(User).where(User.login == data.login))
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid login or password",
        )
    if user.status == Status.Inactive:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is inactive",
        )
    token = create_token(user.id, user.role.value)
    return TokenResponse(access_token=token, user=UserMe.model_validate(user))


async def register_user(db: AsyncSession, data: RegisterRequest) -> TokenResponse:
    existing = await db.scalar(select(User).where(User.login == data.login))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Login already exists",
        )
    user = User(
        full_name=data.full_name,
        phone=data.phone,
        login=data.login,
        password_hash=hash_password(data.password),
        role=UserRole.User,
        status=Status.Active,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    token = create_token(user.id, user.role.value)
    return TokenResponse(access_token=token, user=UserMe.model_validate(user))
