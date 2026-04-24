from __future__ import annotations

from datetime import date

from sqlalchemy import Boolean, Date, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.src.database import Model


class ScheduleModel(Model):
    __tablename__ = "schedules"
    __table_args__ = (
        UniqueConstraint("master_id", "work_date", name="uq_schedule_master_date"),
        {"extend_existing": True},
    )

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

    work_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    is_working: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    master = relationship("UserModel")