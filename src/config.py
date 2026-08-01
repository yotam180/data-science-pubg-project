"""
Global constants and environment config.
All other modules import from here — nothing imports back into this file.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# ── API ────────────────────────────────────────────────────────────────────────

BASE_URL         = "https://api.pubg.com/shards/steam"
CALLS_PER_MINUTE = 10


def get_api_key(index: int = 1) -> str:
    """
    Return the API key for the given 1-based index.
    Key 1 checks PUBG_API_KEY then PUBG_API_KEY_1.
    Keys 2+ check PUBG_API_KEY_<index> only.
    """
    if index == 1:
        key = os.environ.get("PUBG_API_KEY") or os.environ.get("PUBG_API_KEY_1", "")
    else:
        key = os.environ.get(f"PUBG_API_KEY_{index}", "")
    if not key:
        raise ValueError(
            f"API key {index} not found. "
            f"Set PUBG_API_KEY{'_' + str(index) if index > 1 else ''} in .env"
        )
    return key.strip()


def get_api_headers(index: int = 1) -> dict:
    return {
        "Authorization": f"Bearer {get_api_key(index)}",
        "Accept": "application/vnd.api+json",
    }


# Default headers (key 1) — kept for backwards compat with existing callers
API_HEADERS = get_api_headers(1)

# ── Collection filters ─────────────────────────────────────────────────────────

ALLOWED_GAME_MODES = {"squad"}
MIN_REAL_PLAYERS   = 5

# ── Paths ──────────────────────────────────────────────────────────────────────

DATA_DIR             = Path("data")
RAW_DIR              = DATA_DIR / "raw" / "telemetry"
RAW_MATCHES_DIR      = DATA_DIR / "raw" / "matches"
RAW_PLAYERS_DIR         = DATA_DIR / "raw" / "players_lifetime"
RAW_PLAYERS_MATCHES_DIR = DATA_DIR / "raw" / "players_matches"
PROCESSED_DIR        = DATA_DIR / "processed"
POSITIONS_DIR        = PROCESSED_DIR / "positions"
STATE_DB             = DATA_DIR / "state" / "collection.db"
