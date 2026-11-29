from fastapi import FastAPI, Depends, HTTPException, Query
from datetime import date
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import MaintenanceOrder
from app.schemas import(
    OrderClose,
    OrderCreate,
    OrderPage,
    OrderOut
)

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
    order.status = "closed"
    order.closed_on = date.today()
    order.cost = data.cost
    db.commit()
    db.refresh(order)
    return order
