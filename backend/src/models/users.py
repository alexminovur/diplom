from __future__ import annotations

from sqlalchemy import String, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from datetime import datetime, timezone
from typing import Literal, Optional

from backend.src.database import Model

UserRole = Literal["client", "master", "manager", "admin"]

class UserModel(Model):
    __tablename__ = "users"
    __table_args__ = {'extend_existing': True}

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=True,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=True,
    )

    phone: Mapped[Optional[str]] = mapped_column(
        String(32),
        index=True,
        nullable=True,
    )

    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="client",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    orders_as_client = relationship("OrderModel", foreign_keys="OrderModel.client_id", back_populates="client")
    orders_as_manager = relationship("OrderModel", foreign_keys="OrderModel.manager_id", back_populates="manager")
    orders_as_master = relationship("OrderModel", foreign_keys="OrderModel.master_id", back_populates="master")
    devices = relationship("DevicesModel", back_populates="owner")