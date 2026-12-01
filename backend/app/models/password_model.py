from app.core.db import Base

from sqlalchemy import String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Password(Base):
    __tablename__ = "password"

    id: Mapped[int] = mapped_column(primary_key=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("source.id",ondelete="CASCADE"))
    client_id: Mapped[int | None] = mapped_column(ForeignKey("client.id",ondelete="SET NULL"))
    login: Mapped[str] = mapped_column(String(255))
    password_encrypted: Mapped[str] = mapped_column(Text)
    comment: Mapped[str] = mapped_column(Text,nullable=True)

    source: Mapped["Source"] = relationship(back_populates="passwords")