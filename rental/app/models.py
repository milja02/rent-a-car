from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Rental(Base):
    __tablename__ = "rentals"

    id: Mapped[int] = mapped_column(primary_key=True)
    reservation_id: Mapped[int] = mapped_column(unique=True)
    customer_id: Mapped[int] = mapped_column(index=True)
    vehicle_id: Mapped[int] = mapped_column(index=True)
    category: Mapped[str] = mapped_column(String(10))
    days: Mapped[int]
    status: Mapped[str] = mapped_column(String(10), default="active")
    odometer_out: Mapped[int]
    fuel_out: Mapped[Decimal] = mapped_column(Numeric(5, 1))
    odometer_in: Mapped[int | None]
    fuel_in: Mapped[Decimal | None] = mapped_column(Numeric(5, 1))
    damage_report: Mapped[str] = mapped_column(Text, default="")
    invoice_id: Mapped[int | None]
    picked_up_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    returned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
