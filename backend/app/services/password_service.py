from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decrypt, encrypt, generate_password
from app.models.client_model import Client
from app.models.enums.userRole import UserRole
from app.models.password_model import Password
from app.models.source_model import Source
from app.models.user_model import User
from app.models.user_password_access import UserPasswordAccess
from app.schemas.password import (
    BulkGenerateOut,
    PasswordAccessUserOut,
    PasswordCreate,
    PasswordListResponse,
    PasswordOut,
    PasswordUpdate,
)
from app.services.access_service import (
    get_password_users_map,
    get_user_accessible_password_ids,
)


async def build_password_out_list(
    db: AsyncSession, passwords: list[Password]
) -> list[PasswordOut]:
    if not passwords:
        return []
    source_ids = {p.source_id for p in passwords}
    client_ids = {p.client_id for p in passwords if p.client_id is not None}

    sources = (
        await db.scalars(select(Source).where(Source.id.in_(source_ids)))
    ).all()
    source_map = {s.id: s for s in sources}

    client_map: dict[int, Client] = {}
    if client_ids:
        clients = (
            await db.scalars(select(Client).where(Client.id.in_(client_ids)))
        ).all()
        client_map = {c.id: c for c in clients}

    users_map = await get_password_users_map(db, passwords)

    items: list[PasswordOut] = []
    for p in passwords:
        src = source_map.get(p.source_id)
        cli = client_map.get(p.client_id) if p.client_id is not None else None
        items.append(
            PasswordOut(
                id=p.id,
                source_id=p.source_id,
                source_name=src.name if src else "",
                source_logo=src.logo if src else None,
                client_id=p.client_id,
                client_name=cli.full_name if cli else None,
                login=p.login,
                password=decrypt(p.password_encrypted),
                comment=p.comment,
                users_count=len(users_map.get(p.id, set())),
            )
        )
    return items


async def list_passwords(
    db: AsyncSession,
    current_user: User,
    search: str | None = None,
    source_id: int | None = None,
    client_id: int | None = None,
    user_id: int | None = None,
) -> PasswordListResponse:
    stmt = select(Password).order_by(Password.id.desc())
    if source_id is not None:
        stmt = stmt.where(Password.source_id == source_id)
    if client_id is not None:
        stmt = stmt.where(Password.client_id == client_id)

    passwords = list((await db.scalars(stmt)).all())

    if current_user.role != UserRole.Admin:
        allowed_ids = await get_user_accessible_password_ids(db, current_user.id)
        passwords = [p for p in passwords if p.id in allowed_ids]

    if user_id is not None:
        target_ids = await get_user_accessible_password_ids(db, user_id)
        passwords = [p for p in passwords if p.id in target_ids]

    items = await build_password_out_list(db, passwords)

    if search:
        q = search.strip().lower()
        items = [
            item
            for item in items
            if q in item.source_name.lower()
            or q in item.login.lower()
            or (item.comment and q in item.comment.lower())
            or (item.client_name and q in item.client_name.lower())
        ]

    filtered_pwd_ids = {item.id for item in items}
    filtered_pwds = [p for p in passwords if p.id in filtered_pwd_ids]
    users_map = await get_password_users_map(db, filtered_pwds)
    unique_users: set[int] = set()
    for uids in users_map.values():
        unique_users.update(uids)

    return PasswordListResponse(
        items=items,
        total_passwords=len(items),
        total_users_with_access=len(unique_users),
    )


async def create_password(db: AsyncSession, data: PasswordCreate) -> PasswordOut:
    source = await db.scalar(select(Source).where(Source.id == data.source_id))
    if not source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Source not found"
        )
    if data.client_id is not None:
        client = await db.scalar(select(Client).where(Client.id == data.client_id))
        if not client:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Client not found"
            )
    pwd = Password(
        source_id=data.source_id,
        client_id=data.client_id,
        login=data.login,
        password_encrypted=encrypt(data.password),
        comment=data.comment,
    )
    db.add(pwd)
    await db.commit()
    await db.refresh(pwd)
    out = await build_password_out_list(db, [pwd])
    return out[0]


async def update_password(
    db: AsyncSession, password_id: int, data: PasswordUpdate
) -> PasswordOut:
    pwd = await db.scalar(select(Password).where(Password.id == password_id))
    if not pwd:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Password not found"
        )
    payload = data.model_dump(exclude_unset=True)
    if "source_id" in payload and payload["source_id"] is not None:
        source = await db.scalar(
            select(Source).where(Source.id == payload["source_id"])
        )
        if not source:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Source not found"
            )
        pwd.source_id = payload["source_id"]
    if "client_id" in payload:
        if payload["client_id"] is not None:
            client = await db.scalar(
                select(Client).where(Client.id == payload["client_id"])
            )
            if not client:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Client not found"
                )
        pwd.client_id = payload["client_id"]
    if "login" in payload and payload["login"] is not None:
        pwd.login = payload["login"]
    if "password" in payload and payload["password"] is not None:
        pwd.password_encrypted = encrypt(payload["password"])
    if "comment" in payload:
        pwd.comment = payload["comment"]

    await db.commit()
    await db.refresh(pwd)
    out = await build_password_out_list(db, [pwd])
    return out[0]


async def delete_password(db: AsyncSession, password_id: int) -> None:
    pwd = await db.scalar(select(Password).where(Password.id == password_id))
    if not pwd:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Password not found"
        )
    await db.delete(pwd)
    await db.commit()


async def bulk_generate_for_user(db: AsyncSession, user_id: int) -> BulkGenerateOut:
    user = await db.scalar(select(User).where(User.id == user_id))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    pwd_ids = await get_user_accessible_password_ids(db, user_id)
    if not pwd_ids:
        return BulkGenerateOut(updated_count=0)
    passwords = (
        await db.scalars(select(Password).where(Password.id.in_(pwd_ids)))
    ).all()
    for p in passwords:
        p.password_encrypted = encrypt(generate_password())
    await db.commit()
    return BulkGenerateOut(updated_count=len(passwords))


async def list_password_accesses(
    db: AsyncSession, password_id: int, search: str | None = None
) -> list[PasswordAccessUserOut]:
    pwd = await db.scalar(select(Password).where(Password.id == password_id))
    if not pwd:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Password not found"
        )
    rows = (
        await db.execute(
            select(User, UserPasswordAccess.created_at)
            .join(UserPasswordAccess, UserPasswordAccess.user_id == User.id)
            .where(UserPasswordAccess.password_id == password_id)
            .order_by(UserPasswordAccess.created_at.desc())
        )
    ).all()
    items = [
        PasswordAccessUserOut(
            user_id=u.id,
            full_name=u.full_name,
            phone=u.phone,
            login=u.login,
            created_at=created_at,
        )
        for u, created_at in rows
    ]
    if search:
        q = search.strip().lower()
        items = [
            i
            for i in items
            if q in i.full_name.lower()
            or q in i.phone.lower()
            or q in i.login.lower()
        ]
    return items


async def grant_password_access(
    db: AsyncSession, password_id: int, user_id: int
) -> None:
    pwd = await db.scalar(select(Password).where(Password.id == password_id))
    if not pwd:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Password not found"
        )
    user = await db.scalar(select(User).where(User.id == user_id))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    existing = await db.scalar(
        select(UserPasswordAccess).where(
            UserPasswordAccess.password_id == password_id,
            UserPasswordAccess.user_id == user_id,
        )
    )
    if not existing:
        db.add(UserPasswordAccess(user_id=user_id, password_id=password_id))
        await db.commit()


async def revoke_password_access(
    db: AsyncSession, password_id: int, user_id: int
) -> None:
    existing = await db.scalar(
        select(UserPasswordAccess).where(
            UserPasswordAccess.password_id == password_id,
            UserPasswordAccess.user_id == user_id,
        )
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Access record not found"
        )
    await db.delete(existing)
    await db.commit()
