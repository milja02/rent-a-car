import os
from contextvars import ContextVar

import jwt
from django.http import JsonResponse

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


class JwtAuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        if path in ("/health", "/openapi.json") or path.startswith("/docs") or path.startswith("/static"):
            return self.get_response(request)
        if path == "/login" and request.method == "POST":
            return self.get_response(request)
        if path == "/customers" and request.method == "POST":
            return self.get_response(request)
        try:
            header = check_header(request.META.get("HTTP_AUTHORIZATION", ""))
        except TokenError as err:
            return JsonResponse({"detail": err.message}, status=401)
        token = authorization.set(header)
        try:
            return self.get_response(request)
        finally:
            authorization.reset(token)
