from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.src.database import Model


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class OrderMetricsModel(Model):
    __tablename__ = "order_metrics"
    __table_args__ = {"extend_existing": True}

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    order_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("orders.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )

    master_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utcnow,
    )

    assigned_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # В секундах, чтобы удобно агрегировать в SQL.
    time_to_assign: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    # В секундах от создания заявки до завершения.
    time_to_complete: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    order = relationship("OrderModel")
    master = relationship("UserModel")

