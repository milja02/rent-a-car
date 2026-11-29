import os

import httpx
from fastapi import HTTPException

client = httpx.Client(base_url=os.environ["VEHICLE_URL"], timeout=5)


def set_vehicle_status(vehicle_id: int, status: str) -> None:
    try:
        response = client.post(f"/vehicles/{vehicle_id}/status", json={"status": status})
    except httpx.RequestError:
        raise HTTPException(503, "Vehicle service is unavailable")
    if response.status_code == 404:
        raise HTTPException(404, "Vehicle not found")
    if response.status_code == 409:
        raise HTTPException(409, response.json()["detail"])
    if response.status_code != 200:
        raise HTTPException(502, "Vehicle service returned an error")
