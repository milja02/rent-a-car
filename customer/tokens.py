import os
from contextvars import ContextVar
from datetime import datetime, timedelta, timezone

import jwt

authorization = ContextVar("authorization", default="")
ALGORITHM = "HS256"
MINUTES = 30


class TokenError(Exception):
    def __init__(self, message):
        self.message = message


def _secret():
    secret = os.environ.get("JWT_SECRET")
    if not secret:
        raise SystemExit("environment variable JWT_SECRET is required")
    return secret


def make_token(user_id, name):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "name": name,
        "iat": now,
        "exp": now + timedelta(minutes=MINUTES),
    }
    return jwt.encode(payload, _secret(), algorithm=ALGORITHM)


def read_token(token):
    """Check a token. Other services use this with the same JWT_SECRET."""
    try:
        payload = jwt.decode(token, _secret(), algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise TokenError("Token has expired.")
    except jwt.InvalidTokenError:
        raise TokenError("Token is not valid.")
    if not all(key in payload for key in ("sub", "name", "iat", "exp")):
        raise TokenError("Token is not valid.")
    return payload


def check_header(header):
    if not header or not header.lower().startswith("bearer "):
        raise TokenError("Token is missing.")
    token = header.split(" ", 1)[1].strip()
    if not token:
        raise TokenError("Token is missing.")
    read_token(token)
    return "Bearer " + token


def auth_headers():
    value = authorization.get()
    if not value:
        return {}
    return {"Authorization": value}
