from __future__ import annotations

from enum import Enum
from sqlalchemy import String, Text, DateTime, ForeignKey, Integer, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship

from datetime import datetime, timezone

from src.database import Model


class OrderStatus(str, Enum):
    NEW = "new"
    DIAGNOSTICS = "diagnostics"
    AWAITING_APPROVAL = "awaiting_approval"
    AWAITING_PARTS = "awaiting_parts"
    IN_REPAIR = "in_repair"
    READY_FOR_PICKUP = "ready_for_pickup"
    CANCELLED = "cancelled"
    COMPLETED = "completed"

    @classmethod
    def _missing_(cls, value):
        if not isinstance(value, str):
            return None

        normalized = value.strip().lower().replace("ё", "е")
        aliases = {
            "новый": cls.NEW,
            "на диагностике": cls.DIAGNOSTICS,
            "ожидает согласования": cls.AWAITING_APPROVAL,
            "ожидает запчастей": cls.AWAITING_PARTS,
            "в ремонте": cls.IN_REPAIR,
            "готов / ожидает выдачи": cls.READY_FOR_PICKUP,
            "готов/ожидает выдачи": cls.READY_FOR_PICKUP,
            "отменён": cls.CANCELLED,
            "отменен": cls.CANCELLED,
            "завершён": cls.COMPLETED,
            "завершен": cls.COMPLETED,
            # Легаси-значения для обратной совместимости с текущим фронтом.
            "accepted": cls.DIAGNOSTICS,
            "in_progress": cls.IN_REPAIR,
            "done": cls.COMPLETED,
        }
        return aliases.get(normalized)


StatusOrder = OrderStatus
DifficultOrder = str
PriorityOrder = str


def normalize_order_status(value: str | OrderStatus | None) -> str | None:
    if value is None:
        return None
    return OrderStatus(value).value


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
        default=OrderStatus.NEW.value
    )

    priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="normal",
    )

    total_price: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    problem: Mapped[str | None] = mapped_column(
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
