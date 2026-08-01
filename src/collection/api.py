"""Rate-limited PUBG API client."""

import threading
import time

import requests

from ..config import API_HEADERS, BASE_URL, CALLS_PER_MINUTE


class _RateLimiter:
    def __init__(self, calls_per_minute: int = CALLS_PER_MINUTE):
        self._interval = 60.0 / calls_per_minute
        self._last     = 0.0
        self._lock     = threading.Lock()

    def wait(self):
        with self._lock:
            gap = time.monotonic() - self._last
            if gap < self._interval:
                time.sleep(self._interval - gap)
            self._last = time.monotonic()


_limiter = _RateLimiter()


def api_get(url: str, params: dict = None, headers: dict = None) -> dict:
    """
    Rate-limited GET to the PUBG API. Retries once on HTTP 429.

    Pass `headers` to use a specific API key; defaults to key 1 (API_HEADERS).
    Each process has its own rate limiter, so running N processes with N keys
    gives N × 10 req/min total throughput.
    """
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
