from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import guard
from app.billing_client import create_invoice
from app.database import Base, engine, get_db
from app.models import Rental
from app.reservation_client import get_reservation, set_reservation_status
from app.vehicle_client import set_vehicle_status, update_odometer
from app.schemas import DamageUpdate, PickupUpdate, RentalCreate, RentalOut, RentalPage, RentalReturn


@asynccontextmanager
async def lifespan(_app):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Rental API", version="1.0.0", lifespan=lifespan)
guard(app)


def get_rental(db: Session, rental_id: int) -> Rental:
    rental = db.get(Rental, rental_id)
    if rental is None:
        raise HTTPException(404, "Rental not found")
    return rental


@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(select(1))
    return {"status": "ok"}


@app.get("/rentals", response_model=RentalPage)
def list_rentals(
    vehicle_id: int | None = None,
    status: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = select(Rental)
    if vehicle_id is not None:
        query = query.where(Rental.vehicle_id == vehicle_id)
    if status:
        query = query.where(Rental.status == status)
    count = db.scalar(select(func.count()).select_from(query.subquery()))
    rows = db.scalars(
        query.order_by(Rental.id).offset((page - 1) * page_size).limit(page_size)
    ).all()
    return {"count": count, "page": page, "page_size": page_size, "results": rows}


@app.get("/rentals/{rental_id}", response_model=RentalOut)
def read_rental(rental_id: int, db: Session = Depends(get_db)):
    return get_rental(db, rental_id)


@app.get("/vehicles/{vehicle_id}/rentals", response_model=RentalPage)
def rentals_of_vehicle(
    vehicle_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = select(Rental).where(Rental.vehicle_id == vehicle_id)
    count = db.scalar(select(func.count()).select_from(query.subquery()))
    rows = db.scalars(
        query.order_by(Rental.id).offset((page - 1) * page_size).limit(page_size)
    ).all()
    return {"count": count, "page": page, "page_size": page_size, "results": rows}


@app.post("/rentals", response_model=RentalOut, status_code=201)
def start_rental(data: RentalCreate, db: Session = Depends(get_db)):
    active = db.scalar(
        select(Rental.id).where(Rental.vehicle_id == data.vehicle_id, Rental.status == "active").limit(1)
    )
    if active:
        raise HTTPException(409, "Vehicle already has an active rental")
    reservation = get_reservation(data.reservation_id)
    if (
        reservation["customer_id"] != data.customer_id
        or reservation["vehicle_id"] != data.vehicle_id
        or reservation["category"] != data.category
    ):
        raise HTTPException(400, "Rental does not match the reservation")
    if reservation["status"] != "confirmed":
        raise HTTPException(409, "Only a confirmed reservation can be picked up")
    set_vehicle_status(data.vehicle_id, "rented")
    set_reservation_status(data.reservation_id, "active")
    rental = Rental(
        reservation_id=data.reservation_id,
        customer_id=data.customer_id,
        vehicle_id=data.vehicle_id,
        category=data.category,
        days=data.days,
        odometer_out=data.odometer_out,
        fuel_out=data.fuel_out,
    )
    db.add(rental)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Reservation already has a rental")
    db.refresh(rental)
    return rental


@app.put("/rentals/{rental_id}", response_model=RentalOut)
def update_damage(rental_id: int, data: DamageUpdate, db: Session = Depends(get_db)):
    rental = get_rental(db, rental_id)
    if rental.status != "active":
        raise HTTPException(409, "Damage report can be changed only while the rental is active")
    rental.damage_report = data.damage_report
    db.commit()
    db.refresh(rental)
    return rental


@app.put("/rentals/{rental_id}/pickup", response_model=RentalOut)
def update_pickup(rental_id: int, data: PickupUpdate, db: Session = Depends(get_db)):
    rental = get_rental(db, rental_id)
    if rental.status != "active":
        raise HTTPException(409, "Pickup readings can be changed only while the rental is active")
    rental.odometer_out = data.odometer_out
    rental.fuel_out = data.fuel_out
    db.commit()
    db.refresh(rental)
    return rental


@app.post("/rentals/{rental_id}/return", response_model=RentalOut)
def return_rental(rental_id: int, data: RentalReturn, db: Session = Depends(get_db)):
    rental = get_rental(db, rental_id)
    if rental.status != "active":
        raise HTTPException(409, "Rental is already returned")
    if data.odometer_in < rental.odometer_out:
        raise HTTPException(400, "Odometer cannot decrease")
    update_odometer(rental.vehicle_id, data.odometer_in, data.fuel_in)
    invoice_id = create_invoice(
        rental, data.late_hours, data.missing_fuel_liters, data.damage_amount
    )
    set_vehicle_status(rental.vehicle_id, "available")
    set_reservation_status(rental.reservation_id, "completed")
    rental.status = "returned"
    rental.odometer_in = data.odometer_in
    rental.fuel_in = data.fuel_in
    rental.invoice_id = invoice_id
    rental.returned_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(rental)
    return rental


@app.delete("/rentals/{rental_id}", status_code=204)
def delete_rental(rental_id: int, db: Session = Depends(get_db)):
    rental = get_rental(db, rental_id)
    if rental.status != "returned":
        raise HTTPException(409, "Return the vehicle before deleting the rental")
    db.delete(rental)
    db.commit()


@app.delete("/vehicles/{vehicle_id}/rentals", status_code=204)
def delete_returned_for_vehicle(vehicle_id: int, db: Session = Depends(get_db)):
    rows = db.scalars(
        select(Rental).where(Rental.vehicle_id == vehicle_id, Rental.status == "returned")
    ).all()
    if not rows:
        raise HTTPException(404, "No returned rentals for this vehicle")
    for rental in rows:
        db.delete(rental)
    db.commit()
