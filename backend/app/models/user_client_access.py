from app.core.db import Base
from datetime import datetime

from sqlalchemy import ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

class UserClientAccess(Base):
    __tablename__ = "userclientaccess"

    user_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"),primary_key=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("client.id", ondelete="CASCADE"),nullable=False,primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime,server_default = func.now())