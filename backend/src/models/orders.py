from __future__ import annotations

from sqlalchemy import String, Text, DateTime, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from datetime import datetime, timezone
from typing import Literal

from backend.src.database import Model

StatusOrder = Literal["new", "accepted", "in_progress", "completed", "cancelled"]
DifficultOrder = Literal["unknown", "simple", "medium", "hard"]
PriorityOrder = Literal["normal", "urgent"]

def utcnow(): return datetime.now(timezone.utc)


class OrderModel(Model):
    __tablename__ = "orders"
    __table_args__ = {'extend_existing': True}

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    title: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    client_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True, index=True
    )

    manager_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    master_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    device_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("devices.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    difficult: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="unknown",
    )
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="new"
    )

    priority: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        default="normal",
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

    completed_at: Mapped[datetime | None] = mapped_column(DateTime(
        timezone=True),
        nullable=True
    )

    components = relationship("OrderComponentsModel", back_populates="order")
    client = relationship("UserModel", foreign_keys=[client_id])
    manager = relationship("UserModel", foreign_keys=[manager_id])
    master = relationship("UserModel", foreign_keys=[master_id])
    device = relationship("DevicesModel", foreign_keys=[device_id])
