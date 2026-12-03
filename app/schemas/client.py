from datetime import date
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, field_validator

from app.schemas.plan import PlanResponse
from app.utils.clients_api_helpers import normalize_phone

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
    visits_left: int | str | None = 0

    model_config = ConfigDict(from_attributes=True)

    @field_validator("visits_left", mode="before")
    @classmethod
    def visits_left_unlimited(cls, value: int | None) -> int | str:
        if value is None:
            return "безлимит"
        return value


class ClientAddPlan(BaseModel):
    plan_id: int
