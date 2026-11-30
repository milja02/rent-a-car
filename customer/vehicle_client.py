import json
import os
from urllib.error import URLError
from urllib.request import urlopen


def available_vehicle_count():
    """Ask Vehicle service how many vehicles are free. None means it did not answer."""
    base = os.environ.get("VEHICLE_URL", "").rstrip("/")
    if not base:
        return None
    url = base + "/vehicles?status=available&page_size=1"
    try:
        with urlopen(url, timeout=3) as response:
            body = json.load(response)
            return int(body["count"])
    except (URLError, TimeoutError, ValueError, KeyError, TypeError):
        return None
