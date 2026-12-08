import logging
from datetime import date

from flask import Flask, Response, request
from pathlib import Path

import db
from auth import TokenError, authorization, check_header
from billing_client import quote
from customer_client import eligibility
from vehicle_client import availability

STATUSES = ("created", "confirmed", "active", "completed", "cancelled")
NEXT_STATUS = {
    "created": {"confirmed", "cancelled"},
    "confirmed": {"active", "cancelled"},
    "active": {"completed"},
    "completed": set(),
    "cancelled": set(),
}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
logging.basicConfig(level=logging.INFO)

db.init()
db.migrate()


def error(code, message):
    return {"detail": message}, code


@app.before_request
def require_token():
    authorization.set("")
    if request.path in ("/health", "/openapi.json"):
        return None
    try:
        header = check_header(request.headers.get("Authorization", ""))
    except TokenError as err:
        return error(401, err.message)
    authorization.set(header)


def call_db(fn, *args):
    try:
        return fn(*args), None
    except ValueError as err:
        return None, error(400, str(err))
    except Exception:
        app.logger.exception("database error")
        return None, error(500, "Database error.")


def parsed_id(raw):
    try:
        value = int(raw)
    except (TypeError, ValueError):
        return None
    if value < 1:
        return None
    return value


def json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None
    return data


def text(data, key):
    return str(data.get(key, "")).strip()


def read_date(value):
    value = str(value).strip()
    if len(value) != 10:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def page_args():
    try:
        page = int(request.args.get("page", 1))
        page_size = int(request.args.get("page_size", 20))
    except ValueError:
        return None, error(400, "page and page_size must be numbers.")
    if page < 1:
        return None, error(400, "page must be a positive number.")
    if page_size < 1 or page_size > 100:
        return None, error(400, "page_size must be between 1 and 100.")
    return (page, page_size), None


def trip_from(data):
    customer_id = parsed_id(data.get("customer_id"))
    vehicle_id = parsed_id(data.get("vehicle_id"))
    category = text(data, "category")
    branch = text(data, "pickup_branch")
    pickup_on = read_date(data.get("pickup_on", ""))
    return_on = read_date(data.get("return_on", ""))
    if customer_id is None or vehicle_id is None:
        return None, "customer_id and vehicle_id must be positive numbers."
    if not category or len(category) > 20:
        return None, "category is required and must be at most 20 characters."
    if not branch or len(branch) > 50:
        return None, "pickup_branch is required and must be at most 50 characters."
    if pickup_on is None or return_on is None or return_on <= pickup_on:
        return None, "pickup_on and return_on must be dates YYYY-MM-DD, and return must be later."
    return {
        "customer_id": customer_id,
        "vehicle_id": vehicle_id,
        "category": category,
        "pickup_branch": branch,
        "pickup_on": pickup_on,
        "return_on": return_on,
    }, None


def price_for(category, pickup_on, return_on):
    days = (return_on - pickup_on).days
    total = quote(category, days)
    if total is None:
        return None, error(503, "Billing service is not reachable.")
    if total == "missing":
        return None, error(400, "Category has no price.")
    return total, None


def check_customer(customer_id):
    customer = eligibility(customer_id)
    if customer is None:
        return error(503, "Customer service is not reachable.")
    if customer == "missing":
        return error(404, "Customer not found.")
    if not customer["eligible"]:
        return error(409, f"Customer cannot rent: {customer['reason']}")
    return None


def check_vehicle(vehicle_id, category):
    vehicle = availability(vehicle_id)
    if vehicle is None:
        return error(503, "Vehicle service is not reachable.")
    if vehicle == "missing":
        return error(404, "Vehicle not found.")
    if vehicle["category"] != category:
        return error(400, "Vehicle is not in the requested category.")
    if vehicle["status"] == "retired":
        return error(409, "Vehicle is retired.")
    return None


def load(raw_id):
    reservation_id = parsed_id(raw_id)
    if reservation_id is None:
        return None, error(400, "id must be a positive number.")
    reservation, err = call_db(db.get, reservation_id)
    if err:
        return None, err
    if reservation is None:
        return None, error(404, "Reservation not found.")
    return reservation, None


@app.get("/health")
def health():
    try:
        db.ping()
    except Exception:
        return error(503, "Database is not reachable.")
    return {"status": "ok"}


@app.get("/openapi.json")
def openapi():
    path = Path(__file__).with_name("openapi.json")
    return app.response_class(path.read_bytes(), mimetype="application/json")


@app.get("/reservations")
def list_reservations():
    status = request.args.get("status", "")
    if status and status not in STATUSES:
        return error(400, "status is not valid.")
    raw_customer = request.args.get("customer_id", "")
    customer_id = None
    if raw_customer:
        customer_id = parsed_id(raw_customer)
        if customer_id is None:
            return error(400, "customer_id must be a positive number.")
    pages, err = page_args()
    if err:
        return err
    page, page_size = pages
    found, err = call_db(db.list_reservations, status, customer_id, page, page_size)
    if err:
        return err
    items, count = found
    return {"count": count, "page": page, "page_size": page_size, "results": items}


@app.get("/customers/<raw_customer_id>/reservations")
def reservations_of_customer(raw_customer_id):
    customer_id = parsed_id(raw_customer_id)
    if customer_id is None:
        return error(400, "id must be a positive number.")
    pages, err = page_args()
    if err:
        return err
    page, page_size = pages
    found, err = call_db(db.list_reservations, "", customer_id, page, page_size)
    if err:
        return err
    items, count = found
    return {"count": count, "page": page, "page_size": page_size, "results": items}


@app.get("/reservations/<raw_id>")
def get_reservation(raw_id):
    reservation, err = load(raw_id)
    if err:
        return err
    return reservation


@app.post("/reservations")
def create_reservation():
    data = json_body()
    if data is None:
        return error(400, "Request body must be a JSON object.")
    trip, message = trip_from(data)
    if message:
        return error(400, message)
    err = check_customer(trip["customer_id"]) or check_vehicle(trip["vehicle_id"], trip["category"])
    if err:
        return err
    taken, err = call_db(
        db.is_taken, trip["vehicle_id"], trip["pickup_on"], trip["return_on"]
    )
    if err:
        return err
    if taken:
        return error(409, "Vehicle is already booked for those dates.")
    total, err = price_for(trip["category"], trip["pickup_on"], trip["return_on"])
    if err:
        return err
    trip["quoted_price"] = total
    trip["pickup_on"] = trip["pickup_on"].isoformat()
    trip["return_on"] = trip["return_on"].isoformat()
    reservation, err = call_db(db.insert, trip)
    if err:
        return err
    return reservation, 201


@app.put("/reservations/<raw_id>")
def update_reservation(raw_id):
    current, err = load(raw_id)
    if err:
        return err
    if current["status"] != "created":
        return error(409, "Only a created reservation can change dates or category.")
    data = json_body()
    if data is None:
        return error(400, "Request body must be a JSON object.")
    data["customer_id"] = current["customer_id"]
    data["vehicle_id"] = current["vehicle_id"]
    data["pickup_branch"] = current["pickup_branch"]
    trip, message = trip_from(data)
    if message:
        return error(400, message)
    err = check_vehicle(trip["vehicle_id"], trip["category"])
    if err:
        return err
    taken, err = call_db(
        db.is_taken, trip["vehicle_id"], trip["pickup_on"], trip["return_on"], current["id"]
    )
    if err:
        return err
    if taken:
        return error(409, "Vehicle is already booked for those dates.")
    total, err = price_for(trip["category"], trip["pickup_on"], trip["return_on"])
    if err:
        return err
    saved, err = call_db(
        db.update_trip,
        current["id"],
        {
            "category": trip["category"],
            "pickup_on": trip["pickup_on"].isoformat(),
            "return_on": trip["return_on"].isoformat(),
            "quoted_price": total,
        },
    )
    if err:
        return err
    return saved


@app.put("/reservations/<raw_id>/branch")
def update_branch(raw_id):
    current, err = load(raw_id)
    if err:
        return err
    if current["status"] in ("completed", "cancelled"):
        return error(409, "Branch cannot be changed on a finished reservation.")
    data = json_body()
    if data is None:
        return error(400, "Request body must be a JSON object.")
    branch = text(data, "pickup_branch")
    if not branch or len(branch) > 50:
        return error(400, "pickup_branch is required and must be at most 50 characters.")
    saved, err = call_db(db.update_branch, current["id"], branch)
    if err:
        return err
    return saved


@app.post("/reservations/<raw_id>/confirm")
def confirm_reservation(raw_id):
    return change_status(raw_id, "confirmed", {"created"})


@app.post("/reservations/<raw_id>/cancel")
def cancel_reservation(raw_id):
    return change_status(raw_id, "cancelled", {"created", "confirmed"})


@app.route("/reservations/<raw_id>/status", methods=["PATCH"])
def patch_status(raw_id):
    current, err = load(raw_id)
    if err:
        return err
    data = json_body()
    if data is None:
        return error(400, "Request body must be a JSON object.")
    status = text(data, "status")
    if status not in NEXT_STATUS[current["status"]]:
        return error(409, f"Cannot change status from {current['status']} to {status}.")
    saved, err = call_db(db.update_status, current["id"], status)
    if err:
        return err
    return saved


@app.delete("/reservations/<raw_id>")
def delete_reservation(raw_id):
    reservation_id = parsed_id(raw_id)
    if reservation_id is None:
        return error(400, "id must be a positive number.")
    removed, err = call_db(db.delete, reservation_id)
    if err:
        return err
    if not removed:
        return error(404, "Reservation not found or it is not cancelled.")
    return Response(status=204)


@app.delete("/customers/<raw_customer_id>/reservations")
def delete_customer_reservations(raw_customer_id):
    customer_id = parsed_id(raw_customer_id)
    if customer_id is None:
        return error(400, "id must be a positive number.")
    removed, err = call_db(db.delete_cancelled_for_customer, customer_id)
    if err:
        return err
    if not removed:
        return error(404, "No cancelled reservations for this customer.")
    return Response(status=204)


def change_status(raw_id, status, allowed_from):
    current, err = load(raw_id)
    if err:
        return err
    if current["status"] not in allowed_from:
        return error(409, f"Cannot change status from {current['status']} to {status}.")
    saved, err = call_db(db.update_status, current["id"], status)
    if err:
        return err
    return saved


def text(data, key):
    return str(data.get(key, "")).strip()
