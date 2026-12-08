import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from auth import auth_headers


def availability(vehicle_id):
    base = os.environ.get("VEHICLE_URL", "").rstrip("/")
    if not base:
        return None
    try:
        request = Request(f"{base}/vehicles/{vehicle_id}/availability", headers=auth_headers())
        with urlopen(request, timeout=3) as response:
            return json.load(response)
    except HTTPError as err:
        if err.code == 404:
            return "missing"
        return None
    except (URLError, TimeoutError, ValueError):
        return None
