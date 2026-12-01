from app.core.db import Base
from datetime import datetime

from sqlalchemy import ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

class UserPasswordAccess(Base):
    __tablename__ = "userpasswordaccess"

    user_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"),primary_key=True)
    password_id: Mapped[int] = mapped_column(ForeignKey("password.id", ondelete="CASCADE"),primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime,server_default=func.now())