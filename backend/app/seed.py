import asyncio
import sys

from sqlalchemy import delete, select

from app.core.db import LocalSession, engine
from app.core.security import encrypt, hash_password
from app.models.client_model import Client
from app.models.enums.status import Status
from app.models.enums.userRole import UserRole
from app.models.password_model import Password
from app.models.source_model import Source
from app.models.user_client_access import UserClientAccess
from app.models.user_model import User
from app.models.user_password_access import UserPasswordAccess


async def run_seed(reset: bool = False) -> None:
    async with LocalSession() as db:
        if reset:
            await db.execute(delete(UserPasswordAccess))
            await db.execute(delete(UserClientAccess))
            await db.execute(delete(Password))
            await db.execute(delete(Client))
            await db.execute(delete(Source))
            await db.execute(delete(User))
            await db.commit()
        else:
            existing_admin = await db.scalar(select(User).where(User.login == "admin"))
            if existing_admin:
                return

        admin = User(
            full_name="Олександр Адміненко",
            phone="+380501112233",
            login="admin",
            password_hash=hash_password("admin123"),
            role=UserRole.Admin,
            status=Status.Active,
        )
        u1 = User(
            full_name="Іван Петренко",
            phone="+380672223344",
            login="ivan",
            password_hash=hash_password("user123"),
            role=UserRole.User,
            status=Status.Active,
        )
        u2 = User(
            full_name="Марія Коваленко",
            phone="+380933334455",
            login="maria",
            password_hash=hash_password("user123"),
            role=UserRole.User,
            status=Status.Active,
        )
        u3 = User(
            full_name="Олег Сидоренко",
            phone="+380664445566",
            login="oleg",
            password_hash=hash_password("user123"),
            role=UserRole.User,
            status=Status.Inactive,
        )
        u4 = User(
            full_name="Наталія Мельник",
            phone="+380975556677",
            login="natalia",
            password_hash=hash_password("user123"),
            role=UserRole.User,
            status=Status.Active,
        )
        u5 = User(
            full_name="Дмитро Бондаренко",
            phone="+380636667788",
            login="dmytro",
            password_hash=hash_password("user123"),
            role=UserRole.Admin,
            status=Status.Active,
        )
        db.add_all([admin, u1, u2, u3, u4, u5])
        await db.flush()

        s1 = Source(name="GitHub")
        s2 = Source(name="AWS Console")
        s3 = Source(name="Figma")
        s4 = Source(name="Cloudflare")
        s5 = Source(name="Google Workspace")
        s6 = Source(name="DigitalOcean")
        db.add_all([s1, s2, s3, s4, s5, s6])
        await db.flush()

        c1 = Client(full_name="Тарас Шевченко", phone="+380509998877")
        c2 = Client(full_name="Леся Українка", phone="+380678887766")
        c3 = Client(full_name="Богдан Хмельницький", phone="+380937776655")
        c4 = Client(full_name="Іван Франко", phone="+380956665544")
        c5 = Client(full_name="Григорій Сковорода", phone="+380685554433")
        db.add_all([c1, c2, c3, c4, c5])
        await db.flush()

        passwords = [
            Password(
                source_id=s1.id,
                client_id=c1.id,
                login="taras.dev@github.com",
                password_encrypted=encrypt("Gh#9kL2mPx!4"),
                comment="<p>Основний репозиторій проєкту. <strong>2FA увімкнено</strong>.</p>",
            ),
            Password(
                source_id=s2.id,
                client_id=c1.id,
                login="taras-aws-root",
                password_encrypted=encrypt("Aws$7vN8qR!2"),
                comment="<p>Production AWS акаунт клієнта.</p><ul><li>Регіон: eu-central-1</li></ul>",
            ),
            Password(
                source_id=s3.id,
                client_id=c2.id,
                login="lesya.design@figma.com",
                password_encrypted=encrypt("Fg@5mK9wZ!8"),
                comment="<p>Дизайн-система та макети.</p>",
            ),
            Password(
                source_id=s4.id,
                client_id=c2.id,
                login="dns@lesya.ua",
                password_encrypted=encrypt("Cf!3pQ6xT@1"),
                comment="<p>Керування DNS та SSL-сертифікатами.</p>",
            ),
            Password(
                source_id=s1.id,
                client_id=c3.id,
                login="bogdan.org@github.com",
                password_encrypted=encrypt("Bg*8nW4cV#6"),
                comment="<p>Організація GitHub клієнта.</p>",
            ),
            Password(
                source_id=s5.id,
                client_id=c3.id,
                login="admin@khmelnitsky.ua",
                password_encrypted=encrypt("Gw#4tY7uI@9"),
                comment="<p>Корпоративна пошта Google Workspace.</p>",
            ),
            Password(
                source_id=s6.id,
                client_id=c4.id,
                login="franko-droplet@do.com",
                password_encrypted=encrypt("Do!6rE2wQ$8"),
                comment="<p>Бойовий сервер DigitalOcean.</p>",
            ),
            Password(
                source_id=s4.id,
                client_id=c4.id,
                login="cf@franko.org",
                password_encrypted=encrypt("Cf&9mN3bV!5"),
                comment="<p>CDN та захист від DDoS.</p>",
            ),
            Password(
                source_id=s5.id,
                client_id=c5.id,
                login="skovoroda@academy.ua",
                password_encrypted=encrypt("Sk@2xZ7cV#4"),
                comment="<p>Освітній портал та диск.</p>",
            ),
            Password(
                source_id=s2.id,
                client_id=None,
                login="internal-staging@aws",
                password_encrypted=encrypt("Stg!2hJ9bK$5"),
                comment="<p>Внутрішній staging-сервер компанії.</p>",
            ),
            Password(
                source_id=s6.id,
                client_id=None,
                login="ci-runner@do.com",
                password_encrypted=encrypt("Ci#5pL8mN@3"),
                comment="<p>Спільний CI/CD раннер.</p>",
            ),
        ]
        db.add_all(passwords)
        await db.flush()

        db.add_all(
            [
                UserClientAccess(user_id=u1.id, client_id=c1.id),
                UserClientAccess(user_id=u1.id, client_id=c4.id),
                UserClientAccess(user_id=u2.id, client_id=c2.id),
                UserClientAccess(user_id=u4.id, client_id=c3.id),
                UserPasswordAccess(user_id=u1.id, password_id=passwords[9].id),
                UserPasswordAccess(user_id=u2.id, password_id=passwords[10].id),
                UserPasswordAccess(user_id=u3.id, password_id=passwords[0].id),
                UserPasswordAccess(user_id=u4.id, password_id=passwords[8].id),
                UserPasswordAccess(user_id=u4.id, password_id=passwords[9].id),
            ]
        )
        await db.commit()


if __name__ == "__main__":
    reset_flag = "--reset" in sys.argv

    async def main():
        try:
            await run_seed(reset=reset_flag)
        finally:
            await engine.dispose()

    asyncio.run(main())
