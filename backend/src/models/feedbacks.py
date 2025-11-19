from __future__ import annotations

from sqlalchemy import DateTime, Integer, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from datetime import datetime, timezone
from typing import Literal

from backend.src.database import Model

ReviewGrade = Literal[1, 2, 3, 4, 5]
def utcnow(): return datetime.now(timezone.utc)


class FeedbacksModel(Model):
    __tablename__ = "feedbacks"
    __table_args__ = {'extend_existing': True}

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    client_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    order_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=True,
        index=True
    )

    rating: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0
    )

    comment: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utcnow
    )

    client = relationship("UserModel")
    order = relationship("OrderModel")