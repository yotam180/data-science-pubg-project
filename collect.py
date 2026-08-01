#!/usr/bin/env python3
"""
PUBG Data Collection — entry point.
See docs/pipeline/collection-howto.md for full usage.

    python collect.py collect samples
    python collect.py collect matches [--limit N]
    python collect.py collect parse_meta [--limit N]
    python collect.py collect telemetry [--workers N] [--limit N]
    python collect.py collect process
    python collect.py collect players [--key N] [--limit N]
    python collect.py collect player_matches [--key N] [--limit N]
    python collect.py collect all

    python collect.py debug status
    python collect.py debug inspect <match_id>
    python collect.py debug validate
    python collect.py debug events <match_id>
    python collect.py debug sample_event <match_id> <event_type>
    python collect.py debug parquet_head <table> [--n N]
"""

import fire

from src.collection.collect_cmds import Collect
from src.config import get_api_key
from src.debug.debug_cmds import Debug


class CLI:
    def __init__(self):
        self.collect = Collect()
        self.debug = Debug()


if __name__ == "__main__":
    try:
        get_api_key(1)
    except ValueError:
        print("WARNING: PUBG_API_KEY not set — check your .env file.\n")
    fire.Fire(CLI())
