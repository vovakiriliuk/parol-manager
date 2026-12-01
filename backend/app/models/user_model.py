from app.core.db import Base

from app.models.enums.userRole import UserRole
from app.models.enums.status import Status

from sqlalchemy import String, Enum
from sqlalchemy.orm import Mapped,mapped_column

class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(70))
    phone: Mapped[str] = mapped_column(String(15))
    login: Mapped[str] = mapped_column(String(255),unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    photo: Mapped[str | None] = mapped_column(String(70),nullable=True)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole,native_enum=False))
    status: Mapped[Status] = mapped_column(Enum(Status,native_enum=False))