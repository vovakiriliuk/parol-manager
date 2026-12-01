from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import event

from app.core.config import settings


engine = create_async_engine(
    settings.database_url,
    echo=True
)
@event.listens_for(engine.sync_engine, "connect")
def set_sqlite_pragma(dbapi_connection,connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.close()

LocalSession = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)




class Base(DeclarativeBase):
    pass

# async def create_tables():
#     import app.models

#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)

async def get_db():
    async with LocalSession() as db:
        try:
            yield db
        except Exception:
            await db.rollback()
            raise