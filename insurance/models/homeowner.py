from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class Homeowner(Base):
    __tablename__ = "homeowners"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False)

    homes: Mapped[list["Home"]] = relationship(
        back_populates="homeowner", cascade="all, delete-orphan"
    ) #list of homes to homeowner - one homeowner can have many homes