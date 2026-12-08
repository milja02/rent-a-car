import os

import httpx
from fastapi import HTTPException

from app.auth import auth_headers

client = httpx.Client(base_url=os.environ["BILLING_URL"], timeout=3)


def create_invoice(rental, late_hours, missing_fuel_liters, damage_amount) -> int:
    """Ask Billing to make the invoice. Returns the invoice id."""
    try:
        response = client.post(
            "/invoices",
            headers=auth_headers(),
            json={
                "rental_id": rental.id,
                "reservation_id": rental.reservation_id,
                "category": rental.category,
                "days": rental.days,
                "late_hours": late_hours,
                "missing_fuel_liters": float(missing_fuel_liters),
                "damage_amount": float(damage_amount),
                "extra_charges": 0,
            },
        )
    except httpx.RequestError:
        raise HTTPException(503, "Billing service is not reachable")
    if response.status_code == 400:
        raise HTTPException(400, "Billing rejected the invoice")
    if response.status_code not in (200, 201):
        raise HTTPException(502, "Billing service returned an error")
    return response.json()["id"]
