from app.core.db import Base

from sqlalchemy import String
from sqlalchemy.orm import Mapped,mapped_column

class Client(Base):
    __tablename__ = "client"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(70))
    phone: Mapped[str] = mapped_column(String(15)) 