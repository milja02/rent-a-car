import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from auth import auth_headers


def quote(category, days):
    """Ask Billing for the price. None means it did not answer. 'missing' means no tariff."""
    base = os.environ.get("BILLING_URL", "").rstrip("/")
    if not base:
        return None
    payload = json.dumps({"category": category, "days": days}).encode()
    request = Request(
        base + "/quotes",
        data=payload,
        headers={"Content-Type": "application/json", **auth_headers()},
        method="POST",
    )
    try:
        with urlopen(request, timeout=3) as response:
            body = json.load(response)
            return body["total"]
    except HTTPError as err:
        if err.code == 404:
            return "missing"
        return None
    except (URLError, TimeoutError, ValueError, KeyError, TypeError):
        return None
