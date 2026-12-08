import os
from contextvars import ContextVar

import jwt

authorization = ContextVar("authorization", default="")
SECRET = os.environ.get("JWT_SECRET", "")
if not SECRET:
    raise SystemExit("environment variable JWT_SECRET is required")


class TokenError(Exception):
    def __init__(self, message):
        self.message = message


def read_token(token):
    try:
        payload = jwt.decode(token, SECRET, algorithms=["HS256"])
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


def guard(app):
    from fastapi.responses import JSONResponse

    @app.middleware("http")
    async def require_token(request, call_next):
        path = request.url.path
        if path in ("/health", "/openapi.json", "/docs", "/redoc") or path.startswith("/docs"):
            return await call_next(request)
        try:
            header = check_header(request.headers.get("authorization", ""))
        except TokenError as err:
            return JSONResponse({"detail": err.message}, status_code=401)
        token = authorization.set(header)
        try:
            return await call_next(request)
        finally:
            authorization.reset(token)
