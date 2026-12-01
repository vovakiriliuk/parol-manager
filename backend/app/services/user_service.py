from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models.client_model import Client
from app.models.enums.status import Status
from app.models.password_model import Password
from app.models.user_client_access import UserClientAccess
from app.models.user_model import User
from app.models.user_password_access import UserPasswordAccess
from app.schemas.user import UserCreate, UserListResponse, UserOut, UserUpdate
from app.services.access_service import get_user_accessible_password_ids


async def build_user_out(
    db: AsyncSession,
    user: User,
    all_passwords: list[Password],
) -> tuple[UserOut, set[int], set[int]]:
    accessible_pwd_ids = await get_user_accessible_password_ids(db, user.id)
    direct_client_ids = set(
        (
            await db.scalars(
                select(UserClientAccess.client_id).where(
                    UserClientAccess.user_id == user.id
                )
            )
        ).all()
    )
    user_pwds = [p for p in all_passwords if p.id in accessible_pwd_ids]
    source_ids = {p.source_id for p in user_pwds}
    client_ids = direct_client_ids | {
        p.client_id for p in user_pwds if p.client_id is not None
    }
    return (
        UserOut(
            id=user.id,
            full_name=user.full_name,
            phone=user.phone,
            login=user.login,
            photo=user.photo,
            role=user.role,
            status=user.status,
            clients_count=len(client_ids),
            sources_count=len(source_ids),
            passwords_count=len(user_pwds),
        ),
        client_ids,
        source_ids,
    )


async def list_users(
    db: AsyncSession,
    search: str | None = None,
    client_id: int | None = None,
    source_id: int | None = None,
    status_filter: Status | None = None,
) -> UserListResponse:
    stmt = select(User).order_by(User.id.desc())
    if status_filter is not None:
        stmt = stmt.where(User.status == status_filter)
    users = list((await db.scalars(stmt)).all())
    all_passwords = list((await db.scalars(select(Password))).all())

    items: list[UserOut] = []
    for u in users:
        u_out, u_clients, u_sources = await build_user_out(db, u, all_passwords)
        if client_id is not None and client_id not in u_clients:
            continue
        if source_id is not None and source_id not in u_sources:
            continue
        items.append(u_out)

    if search:
        q = search.strip().lower()
        items = [
            i
            for i in items
            if q in i.full_name.lower()
            or q in i.phone.lower()
            or q in i.login.lower()
        ]

    return UserListResponse(items=items, total_users=len(items))


async def get_user_detail(db: AsyncSession, user_id: int) -> UserOut:
    user = await db.scalar(select(User).where(User.id == user_id))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    all_passwords = list((await db.scalars(select(Password))).all())
    u_out, _, _ = await build_user_out(db, user, all_passwords)
    return u_out


async def create_user(db: AsyncSession, data: UserCreate) -> UserOut:
    existing = await db.scalar(select(User).where(User.login == data.login))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Login already exists"
        )
    user = User(
        full_name=data.full_name,
        phone=data.phone,
        login=data.login,
        password_hash=hash_password(data.password),
        photo=data.photo,
        role=data.role,
        status=data.status,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return await get_user_detail(db, user.id)


async def update_user(
    db: AsyncSession, user_id: int, data: UserUpdate
) -> UserOut:
    user = await db.scalar(select(User).where(User.id == user_id))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    payload = data.model_dump(exclude_unset=True)
    if "login" in payload and payload["login"] is not None and payload["login"] != user.login:
        existing = await db.scalar(
            select(User).where(User.login == payload["login"], User.id != user_id)
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Login already exists"
            )
        user.login = payload["login"]
    if "full_name" in payload and payload["full_name"] is not None:
        user.full_name = payload["full_name"]
    if "phone" in payload and payload["phone"] is not None:
        user.phone = payload["phone"]
    if "password" in payload and payload["password"]:
        user.password_hash = hash_password(payload["password"])
    if "photo" in payload:
        user.photo = payload["photo"]
    if "role" in payload and payload["role"] is not None:
        user.role = payload["role"]
    if "status" in payload and payload["status"] is not None:
        user.status = payload["status"]

    await db.commit()
    await db.refresh(user)
    return await get_user_detail(db, user.id)


async def delete_user(db: AsyncSession, user_id: int) -> None:
    user = await db.scalar(select(User).where(User.id == user_id))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    await db.delete(user)
    await db.commit()


async def grant_passwords_to_user(
    db: AsyncSession, user_id: int, password_ids: list[int]
) -> None:
    user = await db.scalar(select(User).where(User.id == user_id))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    if not password_ids:
        return
    existing = set(
        (
            await db.scalars(
                select(UserPasswordAccess.password_id).where(
                    UserPasswordAccess.user_id == user_id,
                    UserPasswordAccess.password_id.in_(password_ids),
                )
            )
        ).all()
    )
    valid_pwds = set(
        (
            await db.scalars(
                select(Password.id).where(Password.id.in_(password_ids))
            )
        ).all()
    )
    for pid in valid_pwds:
        if pid not in existing:
            db.add(UserPasswordAccess(user_id=user_id, password_id=pid))
    await db.commit()


async def grant_client_to_user(
    db: AsyncSession,
    user_id: int,
    client_id: int,
    password_ids: list[int] | None = None,
) -> None:
    user = await db.scalar(select(User).where(User.id == user_id))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    client = await db.scalar(select(Client).where(Client.id == client_id))
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Client not found"
        )
    if password_ids is None:
        existing = await db.scalar(
            select(UserClientAccess).where(
                UserClientAccess.user_id == user_id,
                UserClientAccess.client_id == client_id,
            )
        )
        if not existing:
            db.add(UserClientAccess(user_id=user_id, client_id=client_id))
            await db.commit()
    else:
        await grant_passwords_to_user(db, user_id, password_ids)


async def revoke_client_from_user(
    db: AsyncSession, user_id: int, client_id: int
) -> None:
    existing = await db.scalar(
        select(UserClientAccess).where(
            UserClientAccess.user_id == user_id,
            UserClientAccess.client_id == client_id,
        )
    )
    if existing:
        await db.delete(existing)
        await db.commit()
