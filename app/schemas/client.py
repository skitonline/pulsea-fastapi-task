from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict

from app.utils.phone import normalize_phone

PhoneStr = Annotated[str, AfterValidator(normalize_phone)]


class ClientBase(BaseModel):
    name: str
    phone: PhoneStr


class ClientCreate(ClientBase):
    pass


class ClientResponse(ClientBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
