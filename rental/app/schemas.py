from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class RentalCreate(BaseModel):
    reservation_id: int = Field(gt=0)
    customer_id: int = Field(gt=0)
    vehicle_id: int = Field(gt=0)
    category: str = Field(min_length=1, max_length=10)
    days: int = Field(ge=1)
    odometer_out: int = Field(ge=0)
    fuel_out: Decimal = Field(ge=0, max_digits=5, decimal_places=1)


class DamageUpdate(BaseModel):
    damage_report: str = Field(min_length=1)


class PickupUpdate(BaseModel):
    odometer_out: int = Field(ge=0)
    fuel_out: Decimal = Field(ge=0, max_digits=5, decimal_places=1)


class RentalReturn(BaseModel):
    odometer_in: int = Field(ge=0)
    fuel_in: Decimal = Field(ge=0, max_digits=5, decimal_places=1)
    late_hours: int = Field(ge=0, default=0)
    missing_fuel_liters: Decimal = Field(ge=0, max_digits=5, decimal_places=1, default=0)
    damage_amount: Decimal = Field(ge=0, max_digits=10, decimal_places=2, default=0)


class RentalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reservation_id: int
    customer_id: int
    vehicle_id: int
    category: str
    days: int
    status: str
    odometer_out: int
    fuel_out: float
    odometer_in: int | None
    fuel_in: float | None
    damage_report: str
    invoice_id: int | None
    picked_up_at: datetime
    returned_at: datetime | None
    created_at: datetime
    updated_at: datetime


class RentalPage(BaseModel):
    count: int
    page: int
    page_size: int
    results: list[RentalOut]
