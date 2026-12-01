from pydantic import BaseModel, ConfigDict


class PlanBase(BaseModel):
    name: str
    amount: int | None
    day: int
    price: int

class PlanCreate(PlanBase):
    pass

class PlanResponse(PlanBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
