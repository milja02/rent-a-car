import os
from datetime import datetime, timedelta, timezone

import jwt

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
        return jwt.decode(token, _secret(), algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise TokenError("Token has expired.")
    except jwt.InvalidTokenError:
        raise TokenError("Token is not valid.")
