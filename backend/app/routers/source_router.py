from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.deps import get_current_user, require_admin
from app.models.user_model import User
from app.schemas.password import PasswordListResponse
from app.schemas.source import (
    SourceCreate,
    SourceListResponse,
    SourceOut,
    SourceUpdate,
)
from app.services import password_service, source_service

router = APIRouter(prefix="/sources", tags=["sources"])


@router.get("", response_model=SourceListResponse)
async def get_sources(
    search: str | None = None,
    source_id: int | None = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await source_service.list_sources(db, current_user, search, source_id)


@router.post("", response_model=SourceOut, status_code=status.HTTP_201_CREATED)
async def create_source(
    data: SourceCreate,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await source_service.create_source(db, data)


@router.patch("/{source_id}", response_model=SourceOut)
async def update_source(
    source_id: int,
    data: SourceUpdate,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await source_service.update_source(db, source_id, data)


@router.delete("/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_source(
    source_id: int,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    await source_service.delete_source(db, source_id)


@router.get("/{source_id}/passwords", response_model=PasswordListResponse)
async def get_source_passwords(
    source_id: int,
    search: str | None = None,
    user_id: int | None = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await password_service.list_passwords(
        db,
        current_user,
        search=search,
        source_id=source_id,
        user_id=user_id,
    )
