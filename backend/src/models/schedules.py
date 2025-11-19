from __future__ import annotations

from sqlalchemy import DateTime, Date, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from datetime import datetime, timezone

from backend.src.database import Model


class ScheduleModel(Model):
    __tablename__ = "schedules"
    __table_args__ = {'extend_existing': True}

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    master_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    work_date: Mapped[Date] = mapped_column(
        Date,
        nullable=False
    )

    start_time: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    end_time: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    master = relationship("UserModel")