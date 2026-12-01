from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.deps import require_admin
from app.models.enums.status import Status
from app.models.user_model import User
from app.schemas.password import PasswordListResponse
from app.schemas.user import (
    GrantClientPasswordsRequest,
    GrantPasswordAccessRequest,
    UserCreate,
    UserListResponse,
    UserOut,
    UserUpdate,
)
from app.services import password_service, user_service

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=UserListResponse)
async def get_users(
    search: str | None = None,
    client_id: int | None = None,
    source_id: int | None = None,
    status_filter: Status | None = None,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await user_service.list_users(db, search, client_id, source_id, status_filter)


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def create_user(
    data: UserCreate,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await user_service.create_user(db, data)


@router.get("/{user_id}", response_model=UserOut)
async def get_user_detail(
    user_id: int,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await user_service.get_user_detail(db, user_id)


@router.patch("/{user_id}", response_model=UserOut)
async def update_user(
    user_id: int,
    data: UserUpdate,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await user_service.update_user(db, user_id, data)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    await user_service.delete_user(db, user_id)


@router.get("/{user_id}/passwords", response_model=PasswordListResponse)
async def get_user_passwords(
    user_id: int,
    search: str | None = None,
    source_id: int | None = None,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await password_service.list_passwords(
        db, admin, search=search, source_id=source_id, user_id=user_id
    )


@router.post("/{user_id}/accesses/passwords", status_code=status.HTTP_204_NO_CONTENT)
async def grant_passwords_access(
    user_id: int,
    data: GrantPasswordAccessRequest,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    await user_service.grant_passwords_to_user(db, user_id, data.password_ids)


@router.post(
    "/{user_id}/accesses/clients/{client_id}", status_code=status.HTTP_204_NO_CONTENT
)
async def grant_client_access(
    user_id: int,
    client_id: int,
    data: GrantClientPasswordsRequest | None = None,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    await user_service.grant_client_to_user(
        db, user_id, client_id, data.password_ids if data else None
    )


@router.delete(
    "/{user_id}/accesses/passwords/{password_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def revoke_user_password_access(
    user_id: int,
    password_id: int,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    await password_service.revoke_password_access(db, password_id, user_id)


@router.delete(
    "/{user_id}/accesses/clients/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def revoke_user_client_access(
    user_id: int,
    client_id: int,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    await user_service.revoke_client_from_user(db, user_id, client_id)
