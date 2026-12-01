from pydantic import BaseModel, ConfigDict


class PlanBase(BaseModel):
    name: str
    visits_count: int | None
    duration_days: int
    price: int

class PlanCreate(PlanBase):
    pass

class PlanResponse(PlanBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
