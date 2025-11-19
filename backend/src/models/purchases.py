from __future__ import annotations

from sqlalchemy import String, DateTime, Integer, ForeignKey, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone

from backend.src.database import Model

def utcnow(): return datetime.now(timezone.utc)


class PurchasesModel(Model):
    __tablename__ = "purchases"
    __table_args__ = {'extend_existing': True}

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    component_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("components.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    # supplier_id: Mapped[int | None] = mapped_column(
    #     Integer,
    #     ForeignKey("suppliers.id", ondelete="SET NULL"),
    #     nullable=True
    # )

    manager_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0
    )

    price_total: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    ordered_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utcnow
    )
    received_at: Mapped[DateTime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    component = relationship("ComponentsModel")
    manager = relationship("UserModel", foreign_keys=[manager_id])