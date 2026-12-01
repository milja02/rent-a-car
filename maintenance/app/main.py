from fastapi import FastAPI, Depends, HTTPException, Query
from datetime import date
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import MaintenanceOrder
from app.schemas import(
    DatesUpdate,
    DescriptionUpdate,
    OrderClose,
    OrderCreate,
    OrderPage,
    OrderOut
)
from app.rental_client import has_active_rental
from app.vehicle_client import set_vehicle_status

app = FastAPI(title="Maintenance API", version="1.0.0")

def get_order(db: Session, order_id:int) -> MaintenanceOrder:
    order = db.get(MaintenanceOrder, order_id)
    if order is None:
        raise HTTPException(404, "Maintenance order not found")
    return order

@app.get("/health", include_in_schema=False)
def health():
    return {"status": "ok"}

@app.get("/maintenance-orders", response_model=OrderPage)
def list_orders(
    vehicle_id: int | None = None,
    status: str | None = None,
    page: int = Query(1,ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query=select(MaintenanceOrder)
    if vehicle_id is not None:
        query = query.where(MaintenanceOrder.vehicle_id ==vehicle_id)
    if status:
        query = query.where(MaintenanceOrder.status==status)
    count = db.scalar(select(func.count()).select_from(query.subquery()))
    orders = db.scalars(
        query.order_by(MaintenanceOrder.id).offset((page - 1) * page_size).limit(page_size)
    ).all()
    return {"count": count, "page": page, "page_size": page_size, "results": orders}


@app.get("/maintenance-orders/{order_id}", response_model=OrderOut)
def read_order(order_id: int, db: Session = Depends(get_db)):
    return get_order(db, order_id)


@app.post("/maintenance-orders", response_model=OrderOut, status_code=201)
def open_order(data: OrderCreate, db: Session = Depends(get_db)):
    open_exists = db.scalar(
        select(MaintenanceOrder.id)
        .where(MaintenanceOrder.vehicle_id == data.vehicle_id, MaintenanceOrder.status == "open")
        .limit(1)
    )
    if open_exists:
        raise HTTPException(409, "Vehicle already has an open maintenance order")
    if has_active_rental(data.vehicle_id):
        raise HTTPException(409, "Vehicle is currently rented")
    set_vehicle_status(data.vehicle_id, "in_service")
    order = MaintenanceOrder(
        vehicle_id=data.vehicle_id,
        description=data.description,
        opened_on=data.opened_on or date.today(),
        due_on=data.due_on,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@app.post("/maintenance-orders/{order_id}/close", response_model=OrderOut)
def close_order(order_id: int, data: OrderClose, db: Session = Depends(get_db)):
    order = get_order(db, order_id)
    if order.status != "open":
        raise HTTPException(409, "Maintenance order is already closed")
    set_vehicle_status(order.vehicle_id, "available")
    order.status = "closed"
    order.closed_on = date.today()
    order.cost = data.cost
    db.commit()
    db.refresh(order)
    return order


@app.put("/maintenance-orders/{order_id}/description", response_model=OrderOut)
def update_description(order_id: int, data: DescriptionUpdate, db: Session = Depends(get_db)):
    order = get_order(db, order_id)
    order.description = data.description
    db.commit()
    db.refresh(order)
    return order


@app.put("/maintenance-orders/{order_id}/dates", response_model=OrderOut)
def update_dates(order_id: int, data: DatesUpdate, db: Session = Depends(get_db)):
    if data.due_on and data.due_on < data.opened_on:
        raise HTTPException(400, "due_on cannot be before opened_on")
    order = get_order(db, order_id)
    order.opened_on = data.opened_on
    order.due_on = data.due_on
    db.commit()
    db.refresh(order)
    return order


@app.delete("/maintenance-orders/{order_id}", status_code=204)
def delete_order(order_id: int, db: Session = Depends(get_db)):
    order = get_order(db, order_id)
    if order.status == "open":
        raise HTTPException(409, "Close the order before deleting it")
    db.delete(order)
    db.commit()


@app.delete("/vehicles/{vehicle_id}/maintenance-orders", status_code=204)
def delete_closed_orders(vehicle_id: int, db: Session = Depends(get_db)):
    db.execute(
        delete(MaintenanceOrder).where(
            MaintenanceOrder.vehicle_id == vehicle_id, MaintenanceOrder.status == "closed"
        )
    )
    db.commit()
