from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.password_model import Password
from app.models.user_client_access import UserClientAccess
from app.models.user_password_access import UserPasswordAccess


async def get_user_accessible_password_ids(
    db: AsyncSession, user_id: int
) -> set[int]:
    direct_rows = await db.scalars(
        select(UserPasswordAccess.password_id).where(
            UserPasswordAccess.user_id == user_id
        )
    )
    client_rows = await db.scalars(
        select(Password.id)
        .join(UserClientAccess, UserClientAccess.client_id == Password.client_id)
        .where(UserClientAccess.user_id == user_id)
    )
    return set(direct_rows.all()) | set(client_rows.all())


async def get_password_users_map(
    db: AsyncSession, passwords: list[Password]
) -> dict[int, set[int]]:
    if not passwords:
        return {}
    pwd_ids = [p.id for p in passwords]
    result: dict[int, set[int]] = {pid: set() for pid in pwd_ids}

    direct_rows = await db.execute(
        select(UserPasswordAccess.password_id, UserPasswordAccess.user_id).where(
            UserPasswordAccess.password_id.in_(pwd_ids)
        )
    )
    for pid, uid in direct_rows.all():
        result[pid].add(uid)

    client_ids = {p.client_id for p in passwords if p.client_id is not None}
    if client_ids:
        client_rows = await db.execute(
            select(UserClientAccess.client_id, UserClientAccess.user_id).where(
                UserClientAccess.client_id.in_(client_ids)
            )
        )
        client_users: dict[int, set[int]] = {}
        for cid, uid in client_rows.all():
            client_users.setdefault(cid, set()).add(uid)
        for p in passwords:
            if p.client_id is not None and p.client_id in client_users:
                result[p.id].update(client_users[p.client_id])

    return result
