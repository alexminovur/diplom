from __future__ import annotations

from sqlalchemy import String, DateTime, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from datetime import datetime, timezone
from typing import Literal

from backend.src.database import Model

def utcnow(): return datetime.now(timezone.utc)

ReportType = Literal["unknown", "finance", "performance", "components_usage"]

class ReportModel(Model):
    __tablename__ = "reports"
    __table_args__ = {'extend_existing': True}

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    manager_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    report_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utcnow
    )

    period_start: Mapped[DateTime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    period_end: Mapped[DateTime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    file_path: Mapped[str | None] = mapped_column(
        String(1024),
        nullable=True
    )

    manager = relationship("UserModel")
