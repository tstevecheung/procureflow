
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, model_validator


ProjectStatus = Literal[
    "draft",
    "sourcing",
    "completed",
    "cancelled",
]


class ProcurementProjectItemCreate(BaseModel):
    product_name: str = Field(min_length=1, max_length=200)
    quantity: Decimal = Field(
        gt=0,
        max_digits=18,
        decimal_places=4,
    )
    unit_of_measure: str = Field(min_length=1, max_length=30)


class ProcurementProjectItemUpdate(BaseModel):
    product_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
    )
    quantity: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=18,
        decimal_places=4,
    )
    unit_of_measure: str | None = Field(
        default=None,
        min_length=1,
        max_length=30,
    )

    @model_validator(mode="after")
    def validate_update_fields(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")

        for field_name in self.model_fields_set:
            if getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null")

        return self


class ProcurementProjectCreate(BaseModel):
    project_name: str = Field(min_length=1, max_length=200)
    description: str | None = None
    items: list[ProcurementProjectItemCreate] = Field(min_length=1)


class ProcurementProjectItemResponse(BaseModel):
    id: int
    product_name: str
    quantity: Decimal
    unit_of_measure: str


class ProcurementProjectResponse(BaseModel):
    id: int
    project_code: str
    project_name: str
    description: str | None
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime
    items: list[ProcurementProjectItemResponse]

class ProcurementProjectListItem(BaseModel):
    id: int
    project_code: str
    project_name: str
    description: str | None
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime


class ProcurementProjectStatusUpdate(BaseModel):
    status: ProjectStatus