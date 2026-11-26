from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


ProjectStatus = Literal[
    "draft",
    "sourcing",
    "completed",
    "cancelled",
]


class ProcurementProjectCreate(BaseModel):
    project_name: str
    product_name: str
    quantity: Decimal = Field(gt=0)
    unit_of_measure: str


class ProcurementProjectResponse(BaseModel):
    id: int
    project_name: str
    product_name: str
    quantity: Decimal
    unit_of_measure: str
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime
