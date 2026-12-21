from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class Home(Base):
    __tablename__ = "homes"

    id: Mapped[int] = mapped_column(primary_key=True)
    #nullable - NOT NULL
    #if mapped is int - automatically nullable = False, to make it true, just use int | None
    homeowner_id: Mapped[int] = mapped_column(ForeignKey("homeowners.id"), nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    year_built: Mapped[int] = mapped_column(Integer, nullable=False)
    estimated_value: Mapped[float] = mapped_column(Float, nullable=False)

    #back_populates - add home to homeowner.home, home.homeowner = homeowner
    homeowner: Mapped["Homeowner"] = relationship(back_populates="homes")
    policies: Mapped[list["Policy"]] = relationship(
        back_populates="home", cascade="all, delete-orphan"
    ) #many - to - one (list -> home)
    #cascade - if you delete home, all the policies related to home should be deleted

