import threading
import time

import requests

from ..config import API_HEADERS, BASE_URL, CALLS_PER_MINUTE


class _RateLimiter:
    """
    Limiter saves us the time we would waste if we waited for the 429 from the API, instead
    we enforce it upon ourselves to save the round-trip + retry time.
    """

    def __init__(self, calls_per_minute: int = CALLS_PER_MINUTE):
        self._interval = 60.0 / calls_per_minute
        self._last = 0.0
        self._lock = threading.Lock()

    def wait(self):
        with self._lock:
            gap = time.monotonic() - self._last
            if gap < self._interval:
                time.sleep(self._interval - gap)
            self._last = time.monotonic()


_limiter = _RateLimiter()


def api_get(
    url: str,
    params: dict[str, object] | None = None,
    headers: dict[str, object] | None = None,
) -> dict:
    _limiter.wait()
    r = requests.get(url, headers=headers or API_HEADERS, params=params, timeout=30)
    if r.status_code == 429:
        print("  [rate limited] sleeping 60s ...")
        time.sleep(60)
        return api_get(url, params, headers)
    r.raise_for_status()
    return r.json()


def samples_url() -> str:
    return f"{BASE_URL}/samples"


def match_url(match_id: str) -> str:
    return f"{BASE_URL}/matches/{match_id}"


def player_url(account_id: str) -> str:
    return f"{BASE_URL}/players/{account_id}"


def player_lifetime_url(account_id: str) -> str:
    return f"{BASE_URL}/players/{account_id}/seasons/lifetime"
