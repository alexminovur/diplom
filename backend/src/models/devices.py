from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import String, Integer, ForeignKey, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.src.database import Model

def utcnow(): return datetime.now(timezone.utc)


class DevicesModel(Model):
    __tablename__ = "devices"
    __table_args__ = {'extend_existing': True}

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    owner_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    brand: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    model: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    serial_number: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        unique=True
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utcnow
    )

    owner = relationship("UserModel", back_populates="devices")
