import logging
import os
from datetime import date, datetime, timezone
from pathlib import Path

from flask import Flask, Response, request

import db
from eligibility import rent_eligibility
from tokens import TokenError, authorization, check_header, make_token
from vehicle_client import available_vehicle_count
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
logging.basicConfig(level=logging.INFO)

db.init()
db.migrate()
if not os.environ.get("JWT_SECRET"):
    raise SystemExit("environment variable JWT_SECRET is required")


def error(code, message):
    return {"detail": message}, code


@app.before_request
def require_token():
    authorization.set("")
    if request.path in ("/health", "/openapi.json"):
        return None
    if request.path == "/login" and request.method == "POST":
        return None
    if request.path == "/customers" and request.method == "POST":
        return None
    try:
        header = check_header(request.headers.get("Authorization", ""))
    except TokenError as err:
        return error(401, err.message)
    authorization.set(header)


def call_db(fn, *args):
    try:
        return fn(*args), None
    except db.Conflict as err:
        return None, error(409, f"{err.field} is already in use.")
    except Exception:
        app.logger.exception("database error")
        return None, error(500, "Database error.")


def parsed_id(raw):
    try:
        value = int(raw)
    except ValueError:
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


def valid_email(email):
    if email.count("@") != 1:
        return False
    name, domain = email.split("@")
    return bool(name) and "." in domain and not domain.startswith(".") and not domain.endswith(".")


def check_customer(data, require_password=False):
    first_name = text(data, "first_name")
    last_name = text(data, "last_name")
    email = text(data, "email").lower()
    phone = text(data, "phone")
    role = text(data, "role")
    number, expires, message = check_licence(text(data, "licence_number"), text(data, "licence_expires_on"))
    if not first_name or len(first_name) > 50:
        return None, "first_name is required and must be at most 50 characters."
    if not last_name or len(last_name) > 50:
        return None, "last_name is required and must be at most 50 characters."
    if not valid_email(email) or len(email) > 200:
        return None, "email must contain one @ and a domain, and be at most 200 characters."
    if not phone or len(phone) > 30:
        return None, "phone is required and must be at most 30 characters."
    if message:
        return None, message
    if role not in ("customer", "employee"):
        return None, "role must be customer or employee."
    cleaned = {
        "name": f"{first_name} {last_name}",
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "phone": phone,
        "licence_number": number,
        "licence_expires_on": expires,
        "role": role,
    }
    if not require_password:
        return cleaned, None
    password = str(data.get("password", ""))
    if len(password) < 6 or len(password) > 100:
        return None, "password is required and must be 6 to 100 characters."
    cleaned["password_hash"] = generate_password_hash(password)
    return cleaned, None


def check_licence(number, expires):
    if not number or len(number) > 30:
        return "", "", "licence_number is required and must be at most 30 characters."
    if len(expires) != 10:
        return "", "", "licence_expires_on must be a date YYYY-MM-DD."
    try:
        date.fromisoformat(expires)
    except ValueError:
        return "", "", "licence_expires_on must be a date YYYY-MM-DD."
    return number, expires, None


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


@app.get("/customers")
def list_customers():
    status = request.args.get("status", "")
    role = request.args.get("role", "")
    if status and status not in ("active", "blocked"):
        return error(400, "status must be active or blocked.")
    if role and role not in ("customer", "employee"):
        return error(400, "role must be customer or employee.")
    pages, err = page_args()
    if err:
        return err
    page, page_size = pages
    found, err = call_db(db.list_customers, status, role, page, page_size)
    if err:
        return err
    items, count = found
    return {"count": count, "page": page, "page_size": page_size, "results": items}


@app.post("/login")
def login():
    data = json_body()
    if data is None:
        return error(400, "Request body must be a JSON object.")
    email = text(data, "email").lower()
    password = str(data.get("password", ""))
    if not valid_email(email) or not password:
        return error(401, "Email or password is wrong.")
    user, err = call_db(db.find_by_email, email)
    if err:
        return err
    if user is None or not user.get("password_hash"):
        return error(401, "Email or password is wrong.")
    if not check_password_hash(user["password_hash"], password):
        return error(401, "Email or password is wrong.")
    if user["status"] != "active":
        return error(401, "Customer is blocked.")
    return {"token": make_token(user["id"], user["name"])}


@app.post("/customers")
def create_customer():
    data = json_body()
    if data is None:
        return error(400, "Request body must be a JSON object.")
    cleaned, message = check_customer(data, require_password=True)
    if message:
        return error(400, message)
    customer, err = call_db(db.insert, cleaned)
    if err:
        return err
    return customer, 201


@app.get("/customers/<raw_id>")
def get_customer(raw_id):
    customer_id = parsed_id(raw_id)
    if customer_id is None:
        return error(400, "id must be a positive number.")
    customer, err = call_db(db.get, customer_id)
    if err:
        return err
    if customer is None:
        return error(404, "Customer not found.")
    return customer


@app.put("/customers/<raw_id>")
def update_customer(raw_id):
    customer_id = parsed_id(raw_id)
    if customer_id is None:
        return error(400, "id must be a positive number.")
    data = json_body()
    if data is None:
        return error(400, "Request body must be a JSON object.")
    cleaned, message = check_customer(data)
    if message:
        return error(400, message)
    customer, err = call_db(db.update, customer_id, cleaned)
    if err:
        return err
    if customer is None:
        return error(404, "Customer not found.")
    return customer


@app.delete("/customers/<raw_id>")
def delete_customer(raw_id):
    customer_id = parsed_id(raw_id)
    if customer_id is None:
        return error(400, "id must be a positive number.")
    removed, err = call_db(db.delete, customer_id)
    if err:
        return err
    if not removed:
        return error(404, "Customer not found.")
    return Response(status=204)


@app.get("/customers/<raw_id>/eligibility")
def customer_eligibility(raw_id):
    customer_id = parsed_id(raw_id)
    if customer_id is None:
        return error(400, "id must be a positive number.")
    customer, err = call_db(db.get, customer_id)
    if err:
        return err
    if customer is None:
        return error(404, "Customer not found.")
    available = available_vehicle_count()
    if available is None:
        return error(503, "Vehicle service is not reachable.")
    expires = date.fromisoformat(customer["licence_expires_on"])
    today = datetime.now(timezone.utc).date()
    eligible, reason = rent_eligibility(customer["status"], expires, today)
    return {
        "id": customer["id"],
        "eligible": eligible,
        "status": customer["status"],
        "licence_expires_on": customer["licence_expires_on"],
        "reason": reason,
        "available_vehicles": available,
    }


@app.put("/customers/<raw_id>/licence")
def update_licence(raw_id):
    customer_id = parsed_id(raw_id)
    if customer_id is None:
        return error(400, "id must be a positive number.")
    data = json_body()
    if data is None:
        return error(400, "Request body must be a JSON object.")
    number, expires, message = check_licence(
        text(data, "licence_number"), text(data, "licence_expires_on")
    )
    if message:
        return error(400, message)
    customer, err = call_db(db.update_licence, customer_id, number, expires)
    if err:
        return err
    if customer is None:
        return error(404, "Customer not found.")
    return customer


# The project description uses PATCH. POST is the same change,
# so the service has two POST operations, as the course requires.
@app.route("/customers/<raw_id>/status", methods=["POST", "PATCH"])
def update_status(raw_id):
    customer_id = parsed_id(raw_id)
    if customer_id is None:
        return error(400, "id must be a positive number.")
    data = json_body()
    if data is None:
        return error(400, "Request body must be a JSON object.")
    status = text(data, "status")
    if status not in ("active", "blocked"):
        return error(400, "status must be active or blocked.")
    customer, err = call_db(db.update_status, customer_id, status)
    if err:
        return err
    if customer is None:
        return error(404, "Customer not found.")
    return customer


@app.delete("/customers/by-email/<email>")
def delete_by_email(email):
    email = email.strip().lower()
    if not valid_email(email) or len(email) > 200:
        return error(400, "email is not valid.")
    removed, err = call_db(db.delete_by_email, email)
    if err:
        return err
    if not removed:
        return error(404, "Customer not found.")
    return Response(status=204)
