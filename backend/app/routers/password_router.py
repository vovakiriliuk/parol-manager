from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.deps import get_current_user, require_admin
from app.core.security import generate_password
from app.models.user_model import User
from app.schemas.password import (
    BulkGenerateOut,
    GeneratedPasswordOut,
    PasswordAccessGrant,
    PasswordAccessUserOut,
    PasswordCreate,
    PasswordListResponse,
    PasswordOut,
    PasswordUpdate,
)
from app.services import password_service

router = APIRouter(prefix="/passwords", tags=["passwords"])


@router.get("", response_model=PasswordListResponse)
async def get_passwords(
    search: str | None = None,
    source_id: int | None = None,
    client_id: int | None = None,
    user_id: int | None = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await password_service.list_passwords(
        db, current_user, search, source_id, client_id, user_id
    )


@router.post("", response_model=PasswordOut, status_code=status.HTTP_201_CREATED)
async def create_password(
    data: PasswordCreate,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await password_service.create_password(db, data)


@router.post("/generate", response_model=GeneratedPasswordOut)
async def generate_new_password(
    length: int = 16,
    _: User = Depends(get_current_user),
):
    return GeneratedPasswordOut(password=generate_password(length))


@router.post("/bulk-generate/{user_id}", response_model=BulkGenerateOut)
async def bulk_generate_passwords(
    user_id: int,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await password_service.bulk_generate_for_user(db, user_id)


@router.patch("/{password_id}", response_model=PasswordOut)
async def update_password(
    password_id: int,
    data: PasswordUpdate,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await password_service.update_password(db, password_id, data)


@router.delete("/{password_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_password(
    password_id: int,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    await password_service.delete_password(db, password_id)


@router.get("/{password_id}/accesses", response_model=list[PasswordAccessUserOut])
async def get_password_accesses(
    password_id: int,
    search: str | None = None,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await password_service.list_password_accesses(db, password_id, search)


@router.post("/{password_id}/accesses", status_code=status.HTTP_204_NO_CONTENT)
async def grant_password_access(
    password_id: int,
    data: PasswordAccessGrant,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    await password_service.grant_password_access(db, password_id, data.user_id)


@router.delete(
    "/{password_id}/accesses/{user_id}", status_code=status.HTTP_204_NO_CONTENT
)
async def revoke_password_access(
    password_id: int,
    user_id: int,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    await password_service.revoke_password_access(db, password_id, user_id)
