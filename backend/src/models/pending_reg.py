from __future__ import annotations

from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, DateTime

from backend.src.database import Model


class PendingRegistration(Model):
    __tablename__ = "pending_registrations"

    id: Mapped[str] = mapped_column(
        String(64),
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    code: Mapped[str] = mapped_column(
        String(8),
        nullable=False
    )

    method: Mapped[str] = mapped_column(
        String(16),
        nullable=True
    )

    tg_chat_id: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc) + timedelta(minutes=5)
    )

    last_sent_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    attempts: Mapped[int] = mapped_column(
        Integer,
        default=0
    )