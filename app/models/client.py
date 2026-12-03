from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base

if TYPE_CHECKING:
    from app.models.plan import Plan
    from app.models.visit import Visit


class Client(Base):
    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100))
    phone: Mapped[str] = mapped_column(unique=True)

    plan_id: Mapped[int | None] = mapped_column(
        ForeignKey("plans.id", ondelete="SET NULL"), default=None
    )
    date_start: Mapped[date | None] = mapped_column(default=None)
    date_end: Mapped[date | None] = mapped_column(default=None)
    visits_left: Mapped[int | None] = mapped_column(default=0)

    plan: Mapped["Plan | None"] = relationship(back_populates="clients")
    visits: Mapped[list["Visit"]] = relationship(back_populates="client")
