import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


def availability(vehicle_id):
    base = os.environ.get("VEHICLE_URL", "").rstrip("/")
    if not base:
        return None
    try:
        with urlopen(f"{base}/vehicles/{vehicle_id}/availability", timeout=3) as response:
            return json.load(response)
    except HTTPError as err:
        if err.code == 404:
            return "missing"
        return None
    except (URLError, TimeoutError, ValueError):
        return None
