from __future__ import annotations

from sqlalchemy import Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.src.database import Model


class OrderComponentsModel(Model):
    __tablename__ = "order_components"
    __table_args__ = {'extend_existing': True}


    order_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("orders.id", ondelete="CASCADE"),
        primary_key=True
    )

    component_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("components.id", ondelete="RESTRICT"),
        primary_key=True
    )

    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1
    )

    order = relationship("OrderModel", back_populates="components")
    component = relationship("ComponentsModel")
