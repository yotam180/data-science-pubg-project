import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


# Calls per minute is dictated by API rate limits
BASE_URL = "https://api.pubg.com/shards/steam"
CALLS_PER_MINUTE = 10


def get_api_key(index: int = 1) -> str:
    """
    Key 1 checks PUBG_API_KEY then PUBG_API_KEY_1.
    Keys 2+ check PUBG_API_KEY_<index> only.

    This is used to parallelize the queries from the API and get more data throughput.
    """
    if index == 1:
        key = os.environ.get("PUBG_API_KEY") or os.environ.get("PUBG_API_KEY_1", "")
    else:
        key = os.environ.get(f"PUBG_API_KEY_{index}", "")

    if not key:
        raise ValueError(f"API key {index} not found. ")

    return key.strip()


def get_api_headers(index: int = 1) -> dict:
    return {
        "Authorization": f"Bearer {get_api_key(index)}",
        "Accept": "application/vnd.api+json",
    }


API_HEADERS = get_api_headers(1)


# TODO: Document why squad is the only allowed game mode
ALLOWED_GAME_MODES = {"squad"}
# TODO: Document why we set the limit to minimum of 5 real players,
# and also show the distribution of real players in the matches we did
# take into account
MIN_REAL_PLAYERS = 5


DATA_DIR = Path("data")
RAW_DIR = DATA_DIR / "raw" / "telemetry"
RAW_MATCHES_DIR = DATA_DIR / "raw" / "matches"
RAW_PLAYERS_DIR = DATA_DIR / "raw" / "players_lifetime"
RAW_PLAYERS_MATCHES_DIR = DATA_DIR / "raw" / "players_matches"
PROCESSED_DIR = DATA_DIR / "processed"
POSITIONS_DIR = PROCESSED_DIR / "positions"
STATE_DB = DATA_DIR / "state" / "collection.db"
