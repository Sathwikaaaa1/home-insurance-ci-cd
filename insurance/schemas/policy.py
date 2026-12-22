from pydantic import BaseModel, ConfigDict, Field
from decimal import Decimal

#pydantic - expects dict. configdict takes the python objects which is returned by sql and changes it to json file which pydantic can understand
#recieve incoming json from client when creates policy so no need to again change it to dict 
class PolicyCreate(BaseModel):
    home_id: int = Field(gt=0) #greater than 0
    coverage_amount: Decimal = Field(gt=0, decimal_places=2)


#gotta post our python objects to json responses
class PolicyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True) #reads data from python object attributes

    id: int
    home_id: int
    coverage_amount: float
    premium: float
    status: str


class PolicyDetail(PolicyRead):
    home_address: str
    owner_name: str