from datetime import date

from pydantic import BaseModel, ConfigDict


class VisitBase(BaseModel):
    pass

class VisitResponse(VisitBase):
    date_visit: date
    model_config = ConfigDict(from_attributes=True)
