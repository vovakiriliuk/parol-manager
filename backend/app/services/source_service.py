from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums.userRole import UserRole
from app.models.password_model import Password
from app.models.source_model import Source
from app.models.user_model import User
from app.schemas.source import (
    SourceCreate,
    SourceListResponse,
    SourceOut,
    SourceUpdate,
)
from app.services.access_service import get_user_accessible_password_ids


async def list_sources(
    db: AsyncSession,
    current_user: User,
    search: str | None = None,
    source_id: int | None = None,
) -> SourceListResponse:
    stmt = select(Source).order_by(Source.id.desc())
    if source_id is not None:
        stmt = stmt.where(Source.id == source_id)
    sources = list((await db.scalars(stmt)).all())

    pwd_stmt = select(Password.id, Password.source_id)
    pwd_rows = (await db.execute(pwd_stmt)).all()

    allowed_ids: set[int] | None = None
    if current_user.role != UserRole.Admin:
        allowed_ids = await get_user_accessible_password_ids(db, current_user.id)

    counts: dict[int, int] = {}
    for pid, sid in pwd_rows:
        if allowed_ids is not None and pid not in allowed_ids:
            continue
        counts[sid] = counts.get(sid, 0) + 1

    items: list[SourceOut] = []
    for s in sources:
        cnt = counts.get(s.id, 0)
        if current_user.role != UserRole.Admin and cnt == 0:
            continue
        items.append(
            SourceOut(
                id=s.id,
                name=s.name,
                logo=s.logo,
                passwords_count=cnt,
            )
        )

    if search:
        q = search.strip().lower()
        items = [i for i in items if q in i.name.lower()]

    total_passwords = sum(i.passwords_count for i in items)
    return SourceListResponse(
        items=items,
        total_sources=len(items),
        total_passwords=total_passwords,
    )


async def create_source(db: AsyncSession, data: SourceCreate) -> SourceOut:
    source = Source(name=data.name, logo=data.logo)
    db.add(source)
    await db.commit()
    await db.refresh(source)
    return SourceOut(
        id=source.id,
        name=source.name,
        logo=source.logo,
        passwords_count=0,
    )


async def update_source(
    db: AsyncSession, source_id: int, data: SourceUpdate
) -> SourceOut:
    source = await db.scalar(select(Source).where(Source.id == source_id))
    if not source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Source not found"
        )
    payload = data.model_dump(exclude_unset=True)
    if "name" in payload and payload["name"] is not None:
        source.name = payload["name"]
    if "logo" in payload:
        source.logo = payload["logo"]
    await db.commit()
    await db.refresh(source)
    cnt = len(
        (
            await db.scalars(
                select(Password.id).where(Password.source_id == source.id)
            )
        ).all()
    )
    return SourceOut(
        id=source.id,
        name=source.name,
        logo=source.logo,
        passwords_count=cnt,
    )


async def delete_source(db: AsyncSession, source_id: int) -> None:
    source = await db.scalar(select(Source).where(Source.id == source_id))
    if not source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Source not found"
        )
    await db.delete(source)
    await db.commit()
