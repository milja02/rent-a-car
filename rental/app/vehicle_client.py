import os

import httpx
from app.auth import auth_headers
from fastapi import HTTPException

client = httpx.Client(base_url=os.environ["VEHICLE_URL"], timeout=3)


def set_vehicle_status(vehicle_id: int, status: str) -> None:
    try:
        response = client.post(f"/vehicles/{vehicle_id}/status", json={"status": status}, headers=auth_headers())
    except httpx.RequestError:
        raise HTTPException(503, "Vehicle service is not reachable")
    if response.status_code == 404:
        raise HTTPException(404, "Vehicle not found")
    if response.status_code == 409:
        raise HTTPException(409, response.json()["detail"])
    if response.status_code != 200:
        raise HTTPException(502, "Vehicle service returned an error")


def update_odometer(vehicle_id: int, odometer_km: int, fuel_level) -> None:
    try:
        response = client.put(
            f"/vehicles/{vehicle_id}/odometer",
            json={"odometer_km": odometer_km, "fuel_level": float(fuel_level)},
            headers=auth_headers(),
        )
    except httpx.RequestError:
        raise HTTPException(503, "Vehicle service is not reachable")
    if response.status_code == 400:
        raise HTTPException(400, response.json())
    if response.status_code != 200:
        raise HTTPException(502, "Vehicle service returned an error")
