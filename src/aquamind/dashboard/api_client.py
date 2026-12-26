"""V09-03: optional reading of the dam table through the local API."""

import json
import os
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

import pandas as pd

from aquamind.dashboard.data import DataUnavailable

VARIABLE = "AQUAMIND_API_URL"


def api_url() -> str | None:
    """Unset means files. Only this computer may be addressed."""
    url = os.environ.get(VARIABLE, "").strip().rstrip("/")
    if not url:
        return None
    parts = urlsplit(url)
    if parts.scheme != "http" or parts.hostname not in ("127.0.0.1", "localhost"):
        raise DataUnavailable(f"{VARIABLE} doit désigner une API locale (http://127.0.0.1:port)")
    return url


def get_json(url: str) -> dict:
    key = os.environ.get("AQUAMIND_API_KEY")
    request = Request(url, headers={"X-API-Key": key} if key else {})
    with urlopen(request, timeout=10) as reply:
        return json.load(reply)


def fetch_dams(url: str, get=get_json) -> pd.DataFrame:
    """Same columns as the dashboard export; an unreachable API is an explicit error."""
    try:
        items = get(f"{url}/api/v1/dams")["items"]
        frame = pd.DataFrame(items)
        frame["date"] = pd.to_datetime(frame["date"], format="%Y-%m-%d")
    except (OSError, ValueError, KeyError) as error:
        raise DataUnavailable("API locale injoignable ou réponse invalide. Aucune valeur de "
                              "remplacement n'est affichée.") from error
    return frame
