from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from insurance.models import Home, Homeowner


class RegistrationRepository:
    def __init__(self, session: Session):
        self.session = session

    def create_homeowner(self, homeowner: Homeowner) -> Homeowner:
        self.session.add(homeowner)
        self.session.commit()
        self.session.refresh(homeowner)
        return homeowner

    def get_homeowner(self, homeowner_id: int) -> Homeowner | None:
        stmt = (
            select(Homeowner)
            .options(joinedload(Homeowner.homes))
            .where(Homeowner.id == homeowner_id)
        )
        return self.session.execute(stmt).unique().scalar_one_or_none()

    def list_homeowners(self) -> list[Homeowner]:
        return list(self.session.scalars(select(Homeowner)).all())

    def create_home(self, home: Home) -> Home:
        self.session.add(home)
        self.session.commit()
        self.session.refresh(home)
        return home

    def get_home(self, home_id: int) -> Home | None:
        return self.session.get(Home, home_id)