from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from backend.src.database import Model


class OrderModel(Model):
    __tablename__ = "orders"
    __table_args__ = {'extend_existing': True}

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    email: Mapped[str] = mapped_column(unique=True, nullable=False)
