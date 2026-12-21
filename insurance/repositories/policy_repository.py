from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from insurance.models import Home, Policy


class PolicyRepository:
    def __init__(self, session: Session):
        self.session = session

    def create_policy(self, policy: Policy) -> Policy:
        self.session.add(policy)
        self.session.commit()
        self.session.refresh(policy)
        return policy

    def get_policy(self, policy_id: int) -> Policy | None:
        #joinedload - left outer join 
        stmt = (
            select(Policy)
            .options(joinedload(Policy.home).joinedload(Home.homeowner))
            .where(Policy.id == policy_id)
        )
        #scalar one or none - result should be either one or none
        return self.session.execute(stmt).unique().scalar_one_or_none()

    #sqlalchemy returns - eg: [(<Policy 1>,), (<Policy 2>,), (<Policy 3>,)], scalars() - unpacks them
    def list_policies(self, status: str | None = None) -> list[Policy]:
        stmt = select(Policy).options(
            joinedload(Policy.home).joinedload(Home.homeowner)
        )
        if status:
            stmt = stmt.where(Policy.status == status)
        return list(self.session.execute(stmt).unique().scalars().all())

    def get_active_policy_for_home(self, home_id: int) -> Policy | None:
        stmt = select(Policy).where(
            Policy.home_id == home_id, Policy.status == "ACTIVE"
        )
        return self.session.scalar(stmt)

    def get_home(self, home_id: int) -> Home | None:
        return self.session.get(Home, home_id)

    def update_policy(self, policy: Policy) -> Policy:
        self.session.commit()
        self.session.refresh(policy)
        return policy