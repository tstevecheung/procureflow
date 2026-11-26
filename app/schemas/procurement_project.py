from decimal import Decimal

from pydantic import BaseModel, Field


class ProcurementProjectCreate(BaseModel):
    project_name: str
    product_name: str
    quantity: Decimal = Field(gt=0)
    unit_of_measure: str