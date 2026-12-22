from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from decimal import Decimal

class HomeownerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    phone: str = Field(min_length=7, max_length=20)
    
    @field_validator("email", mode="before") #before - runs on direct json before pydantic validates it as emailstr
    @classmethod
    def normalize_email(cls, v: str) -> str:
        return v.strip().lower() if isinstance(v, str) else v

class HomeCreate(BaseModel):
    homeowner_id: int = Field(gt=0)
    address: str = Field(min_length=3, max_length=255)
    city: str = Field(min_length=2, max_length=100)
    year_built: int = Field(ge=1800, le=2026)
    estimated_value: Decimal = Field(gt=0, decimal_places=2)


class HomeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    homeowner_id: int
    address: str
    city: str
    year_built: int
    estimated_value: float


class HomeownerRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    phone: str


class HomeownerSummary(HomeownerRead):
    homes: list[HomeRead] = []