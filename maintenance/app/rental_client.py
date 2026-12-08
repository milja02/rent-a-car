import os

import httpx
from app.auth import auth_headers
from fastapi import HTTPException

client = httpx.Client(base_url=os.environ["RENTAL_URL"], timeout=5)


def has_active_rental(vehicle_id: int) -> bool:
    try:
        response = client.get(
            "/rentals",
            params={"vehicle_id": vehicle_id, "status": "active", "page_size": 1},
            headers=auth_headers(),
        )
    except httpx.RequestError:
        raise HTTPException(503, "Rental service is unavailable")
    if response.status_code != 200:
        raise HTTPException(502, "Rental service returned an error")
    return response.json()["count"] > 0
