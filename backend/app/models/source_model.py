from app.core.db import Base

from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Source(Base):
    __tablename__ = "source"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(70))
    logo: Mapped[str] = mapped_column(String(255),nullable=True)

    passwords: Mapped[list["Password"]] = relationship(
      back_populates="source", cascade="all, delete-orphan", passive_deletes=True
    )