from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.deps import get_current_user, require_admin
from app.models.user_model import User
from app.schemas.client import (
    ClientCreate,
    ClientListResponse,
    ClientOut,
    ClientUpdate,
)
from app.schemas.password import PasswordListResponse
from app.services import client_service, password_service

router = APIRouter(prefix="/clients", tags=["clients"])


@router.get("", response_model=ClientListResponse)
async def get_clients(
    search: str | None = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await client_service.list_clients(db, current_user, search)


@router.post("", response_model=ClientOut, status_code=status.HTTP_201_CREATED)
async def create_client(
    data: ClientCreate,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await client_service.create_client(db, data)


@router.patch("/{client_id}", response_model=ClientOut)
async def update_client(
    client_id: int,
    data: ClientUpdate,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await client_service.update_client(db, client_id, data)


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_client(
    client_id: int,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    await client_service.delete_client(db, client_id)


@router.get("/{client_id}/passwords", response_model=PasswordListResponse)
async def get_client_passwords(
    client_id: int,
    search: str | None = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await password_service.list_passwords(
        db, current_user, search=search, client_id=client_id
    )
