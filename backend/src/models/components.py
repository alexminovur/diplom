from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import String, Integer, Float, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from backend.src.database import Model

def utcnow(): return datetime.now(timezone.utc)

class ComponentsModel(Model):
    __tablename__ = "components"
    __table_args__ = {'extend_existing': True}

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    name: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
    )
    price: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    stock_qty: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0
    )

    min_stock: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=5
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utcnow
    )
