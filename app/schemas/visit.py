from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator


class VisitLeftResponse(BaseModel):
    visits_left: int | str = Field(alias="Осталось занятий")

    model_config = ConfigDict(populate_by_name=True)

    @field_validator("visits_left", mode="before")
    @classmethod
    def unlimited(cls, v: int | None) -> int | str:
        return "Безлимит" if v is None else v


class VisitDatesResponse(BaseModel):
    client_name: str = Field(serialization_alias="Клиент")
    visit_dates: list[date] = Field(serialization_alias="Даты посещений")
