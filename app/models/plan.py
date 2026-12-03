from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base

if TYPE_CHECKING:
    from app.models.client import Client
    from app.models.visit import Visit


class Plan(Base):
    __tablename__ = "plans"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    visits_count: Mapped[int | None] = mapped_column(nullable=True)
    duration_days: Mapped[int]
    price: Mapped[int]

    clients: Mapped[list["Client"]] = relationship(back_populates="plan")
    visits: Mapped[list["Visit"]] = relationship(back_populates="plan")
