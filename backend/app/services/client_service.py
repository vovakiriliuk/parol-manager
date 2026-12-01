from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.client_model import Client
from app.models.enums.userRole import UserRole
from app.models.password_model import Password
from app.models.user_client_access import UserClientAccess
from app.models.user_model import User
from app.schemas.client import (
    ClientCreate,
    ClientListResponse,
    ClientOut,
    ClientUpdate,
)
from app.services.access_service import get_user_accessible_password_ids


async def list_clients(
    db: AsyncSession,
    current_user: User,
    search: str | None = None,
) -> ClientListResponse:
    clients = list((await db.scalars(select(Client).order_by(Client.id.desc()))).all())
    pwd_rows = (
        await db.execute(select(Password.id, Password.client_id, Password.source_id))
    ).all()

    allowed_pwd_ids: set[int] | None = None
    allowed_client_ids: set[int] | None = None
    if current_user.role != UserRole.Admin:
        allowed_pwd_ids = await get_user_accessible_password_ids(db, current_user.id)
        direct_clients = (
            await db.scalars(
                select(UserClientAccess.client_id).where(
                    UserClientAccess.user_id == current_user.id
                )
            )
        ).all()
        allowed_client_ids = set(direct_clients)
        for pid, cid, _ in pwd_rows:
            if cid is not None and pid in allowed_pwd_ids:
                allowed_client_ids.add(cid)

    client_pwds: dict[int, int] = {}
    client_sources: dict[int, set[int]] = {}
    for pid, cid, sid in pwd_rows:
        if cid is None:
            continue
        if allowed_pwd_ids is not None and pid not in allowed_pwd_ids:
            continue
        client_pwds[cid] = client_pwds.get(cid, 0) + 1
        client_sources.setdefault(cid, set()).add(sid)

    items: list[ClientOut] = []
    for c in clients:
        if allowed_client_ids is not None and c.id not in allowed_client_ids:
            continue
        items.append(
            ClientOut(
                id=c.id,
                full_name=c.full_name,
                phone=c.phone,
                sources_count=len(client_sources.get(c.id, set())),
                passwords_count=client_pwds.get(c.id, 0),
            )
        )

    if search:
        q = search.strip().lower()
        items = [
            i
            for i in items
            if q in i.full_name.lower() or q in i.phone.lower()
        ]

    return ClientListResponse(
        items=items,
        total_clients=len(items),
        total_passwords=sum(i.passwords_count for i in items),
    )


async def create_client(db: AsyncSession, data: ClientCreate) -> ClientOut:
    client = Client(full_name=data.full_name, phone=data.phone)
    db.add(client)
    await db.commit()
    await db.refresh(client)
    return ClientOut(
        id=client.id,
        full_name=client.full_name,
        phone=client.phone,
        sources_count=0,
        passwords_count=0,
    )


async def update_client(
    db: AsyncSession, client_id: int, data: ClientUpdate
) -> ClientOut:
    client = await db.scalar(select(Client).where(Client.id == client_id))
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Client not found"
        )
    payload = data.model_dump(exclude_unset=True)
    if "full_name" in payload and payload["full_name"] is not None:
        client.full_name = payload["full_name"]
    if "phone" in payload and payload["phone"] is not None:
        client.phone = payload["phone"]
    await db.commit()
    await db.refresh(client)
    pwds = (
        await db.execute(
            select(Password.id, Password.source_id).where(Password.client_id == client.id)
        )
    ).all()
    return ClientOut(
        id=client.id,
        full_name=client.full_name,
        phone=client.phone,
        sources_count=len({sid for _, sid in pwds}),
        passwords_count=len(pwds),
    )


async def delete_client(db: AsyncSession, client_id: int) -> None:
    client = await db.scalar(select(Client).where(Client.id == client_id))
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Client not found"
        )
    await db.delete(client)
    await db.commit()
