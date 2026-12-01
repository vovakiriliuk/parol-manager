import unittest

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.core.db import Base
from app.core.security import generate_password, hash_password
from app.models.enums.status import Status
from app.models.enums.userRole import UserRole
from app.models.user_model import User
from app.schemas.auth import LoginRequest
from app.schemas.client import ClientCreate
from app.schemas.password import PasswordCreate, PasswordUpdate
from app.schemas.source import SourceCreate
from app.schemas.user import UserCreate
from app.services import (
    auth_service,
    client_service,
    password_service,
    source_service,
    user_service,
)


class BackendIntegrationTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.engine = create_async_engine(
            "sqlite+aiosqlite:///:memory:",
            poolclass=StaticPool,
            connect_args={"check_same_thread": False},
        )
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        self.session_factory = async_sessionmaker(
            bind=self.engine, class_=AsyncSession, expire_on_commit=False
        )
        async with self.session_factory() as db:
            self.admin = User(
                full_name="Admin User",
                phone="+380501111111",
                login="admin_test",
                password_hash=hash_password("secret123"),
                role=UserRole.Admin,
                status=Status.Active,
            )
            self.regular = User(
                full_name="Regular User",
                phone="+380502222222",
                login="user_test",
                password_hash=hash_password("secret123"),
                role=UserRole.User,
                status=Status.Active,
            )
            db.add_all([self.admin, self.regular])
            await db.commit()
            await db.refresh(self.admin)
            await db.refresh(self.regular)

    async def asyncTearDown(self):
        await self.engine.dispose()

    async def test_auth_and_password_generator(self):
        pwd = generate_password(18)
        self.assertEqual(len(pwd), 18)
        async with self.session_factory() as db:
            res = await auth_service.login_user(
                db, LoginRequest(login="admin_test", password="secret123")
            )
            self.assertEqual(res.user.role, UserRole.Admin)
            self.assertTrue(len(res.access_token) > 10)

    async def test_access_isolation_and_client_inheritance(self):
        async with self.session_factory() as db:
            src = await source_service.create_source(
                db, SourceCreate(name="GitHub")
            )
            cli = await client_service.create_client(
                db, ClientCreate(full_name="Client A", phone="+380503333333")
            )
            p_client = await password_service.create_password(
                db,
                PasswordCreate(
                    source_id=src.id,
                    client_id=cli.id,
                    login="cli_login",
                    password="PlainPassword1!",
                    comment="<p>Note</p>",
                ),
            )
            p_other = await password_service.create_password(
                db,
                PasswordCreate(
                    source_id=src.id,
                    client_id=None,
                    login="other_login",
                    password="OtherPassword2!",
                ),
            )

            user_pwds_before = await password_service.list_passwords(db, self.regular)
            self.assertEqual(user_pwds_before.total_passwords, 0)

            await user_service.grant_client_to_user(db, self.regular.id, cli.id, None)
            user_pwds_after = await password_service.list_passwords(db, self.regular)
            self.assertEqual(user_pwds_after.total_passwords, 1)
            self.assertEqual(user_pwds_after.items[0].id, p_client.id)
            self.assertEqual(user_pwds_after.items[0].password, "PlainPassword1!")

            await password_service.grant_password_access(db, p_other.id, self.regular.id)
            user_pwds_both = await password_service.list_passwords(db, self.regular)
            self.assertEqual(user_pwds_both.total_passwords, 2)

            bulk = await password_service.bulk_generate_for_user(db, self.regular.id)
            self.assertEqual(bulk.updated_count, 2)

            updated = await password_service.update_password(
                db, p_client.id, PasswordUpdate(login="updated_login")
            )
            self.assertEqual(updated.login, "updated_login")

    async def test_user_filters_and_crud(self):
        async with self.session_factory() as db:
            created = await user_service.create_user(
                db,
                UserCreate(
                    full_name="New Member",
                    phone="+380671234567",
                    login="member1",
                    password="PassWord123!",
                ),
            )
            self.assertEqual(created.login, "member1")
            listed = await user_service.list_users(db, search="Member")
            self.assertEqual(listed.total_users, 1)
            await user_service.delete_user(db, created.id)
            listed_after = await user_service.list_users(db, search="Member")
            self.assertEqual(listed_after.total_users, 0)


if __name__ == "__main__":
    unittest.main()
