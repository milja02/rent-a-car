from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel,ConfigDict,Field

class OrderCreate(BaseModel):
    vehicle_id: int = Field(gt=0)
    description: str = Field(min_length=1)
    opened_on: date | None=None
    due_on: date | None = None

class OrderClose(BaseModel):
    cost: Decimal = Field(ge=0, max_digits=10, decimal_places=2)

class DescriptionUpdate(BaseModel):
    description: str = Field(min_length=1)


class DatesUpdate(BaseModel):
    opened_on: date
    due_on: date | None = None


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vehicle_id: int
    description: str
    status: str
    opened_on: date
    due_on: date | None
    closed_on: date | None
    cost: float | None
    created_at: datetime
    updated_at: datetime

class OrderPage(BaseModel):
    count: int
    page: int
    page_size:int
    results: list[OrderOut]