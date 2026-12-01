from typing import Annotated
from datetime import date

from pydantic import AfterValidator, BaseModel, ConfigDict

from app.schemas.plan import PlanResponse
from app.utils.phone import normalize_phone

PhoneStr = Annotated[str, AfterValidator(normalize_phone)]


class ClientBase(BaseModel):
    name: str
    phone: PhoneStr


class ClientCreate(ClientBase):
    pass


class ClientResponse(ClientBase):
    id: int
    plan: PlanResponse | None = None
    date_start: date | None = None
    date_end: date | None = None

    model_config = ConfigDict(from_attributes=True)


class ClientAddPlan(BaseModel):
    plan_id: int
