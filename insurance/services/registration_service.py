from insurance.models import Home, Homeowner
from insurance.repositories import RegistrationRepository
from insurance.schemas import HomeCreate, HomeownerCreate


class RegistrationService:
    def __init__(self, repository: RegistrationRepository):
        self.repository = repository

    def register_homeowner(self, data: HomeownerCreate) -> Homeowner:
        homeowner = Homeowner(**data.model_dump()) #pydantic object to python dict
        return self.repository.create_homeowner(homeowner)

    def get_owner_summary(self, homeowner_id: int) -> Homeowner:
        homeowner = self.repository.get_homeowner(homeowner_id)
        if not homeowner:
            raise LookupError(f"Homeowner {homeowner_id} not found")
        return homeowner

    def list_homeowners(self) -> list[Homeowner]:
        return self.repository.list_homeowners()

    def register_home(self, data: HomeCreate) -> Home:
        if not self.repository.get_homeowner(data.homeowner_id):
            raise LookupError(f"Homeowner {data.homeowner_id} not found")
        home = Home(**data.model_dump())
        return self.repository.create_home(home)