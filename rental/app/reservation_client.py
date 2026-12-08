import os

import httpx
from app.auth import auth_headers
from fastapi import HTTPException

client = httpx.Client(base_url=os.environ["RESERVATION_URL"], timeout=3)


def get_reservation(reservation_id: int) -> dict:
    try:
        response = client.get(f"/reservations/{reservation_id}", headers=auth_headers())
    except httpx.RequestError:
        raise HTTPException(503, "Reservation service is not reachable")
    if response.status_code == 404:
        raise HTTPException(404, "Reservation not found")
    if response.status_code != 200:
        raise HTTPException(502, "Reservation service returned an error")
    return response.json()


def set_reservation_status(reservation_id: int, status: str) -> None:
    try:
        response = client.patch(
            f"/reservations/{reservation_id}/status",
            json={"status": status},
            headers=auth_headers(),
        )
    except httpx.RequestError:
        raise HTTPException(503, "Reservation service is not reachable")
    if response.status_code == 409:
        raise HTTPException(409, response.json()["detail"])
    if response.status_code != 200:
        raise HTTPException(502, "Reservation service returned an error")
