"""
`debug` CLI namespace — inspect state, raw files, and parquet tables.

Usage (from project root):
    python collect.py debug status
    python collect.py debug inspect <match_id>
    python collect.py debug validate
    python collect.py debug events <match_id>
    python collect.py debug sample_event <match_id> <event_type>
    python collect.py debug parquet_head <table> [--n N]
"""

import gzip
import json
from collections import Counter

import pandas as pd

from ..config import POSITIONS_DIR, PROCESSED_DIR, RAW_DIR
from ..collection.db import get_db
from ..storage import read_parquet


class Debug:
    """Inspect collection state, raw files, and processed parquet tables."""

    def status(self):
        """Show row counts by status and the most recent samples calls."""
        db   = get_db()
        rows = db.execute(
            "SELECT status, COUNT(*) AS n FROM matches GROUP BY status ORDER BY n DESC"
        ).fetchall()

        if not rows:
            print("Database is empty. Run:  python collect.py collect samples")
            return

        total = sum(r["n"] for r in rows)
        print(f"\n  {'Status':<22} {'Count':>8}   {'%':>5}")
        print("  " + "-" * 38)
        for r in rows:
            print(f"  {r['status']:<22} {r['n']:>8,}   {100 * r['n'] / total:>4.1f}%")
        print("  " + "-" * 38)
        print(f"  {'TOTAL':<22} {total:>8,}\n")

        calls = db.execute(
            "SELECT date_window, called_at, match_ids_returned, new_ids_added "
            "FROM samples_calls ORDER BY id DESC LIMIT 5"
        ).fetchall()
        if calls:
            print("Recent samples calls:")
            for c in calls:
                print(
                    f"  {c['date_window']}  "
                    f"returned={c['match_ids_returned']:>4}  "
                    f"new={c['new_ids_added']:>4}  "
                    f"at={c['called_at'][:19]}"
                )
        print()

    def inspect(self, match_id: str):
        """
        Show all stored info for a match and whether its files exist on disk.

        Args:
            match_id: The match UUID.
        """
        db  = get_db()
        row = db.execute("SELECT * FROM matches WHERE match_id=?", (match_id,)).fetchone()
        if not row:
            print(f"Match not found in database: {match_id}")
            return

        print(f"\nMatch: {match_id}")
        print("-" * 60)
        for key in row.keys():
            print(f"  {key:<24} {row[key]}")

        gz = RAW_DIR / f"{match_id}.json.gz"
        print(f"\n  raw .json.gz             ", end="")
        if gz.exists():
            print(f"exists  ({gz.stat().st_size / 1e6:.1f} MB)")
        else:
            print("MISSING")

        pos = POSITIONS_DIR / f"{match_id}.parquet"
        print(f"  positions parquet        ", end="")
        if pos.exists():
            n = len(pd.read_parquet(pos, columns=["account_id"]))
            print(f"exists  ({n:,} rows)")
        else:
            print("not found")

        for table in ("knocks", "revives", "kills", "roster", "game_state"):
            p = PROCESSED_DIR / f"{table}.parquet"
            if p.exists():
                df = pd.read_parquet(p, columns=["match_id"])
                n  = int((df["match_id"] == match_id).sum())
                print(f"  {(table + ' parquet'):<24} {n:,} rows for this match")
        print()

    def validate(self):
        """Check that expected files exist for every fetched/processed match."""
        db             = get_db()
        missing_gz     = 0
        missing_pos    = 0
        ok             = 0

        for row in db.execute(
            "SELECT match_id, status FROM matches WHERE status IN ('telem_fetched','processed')"
        ).fetchall():
            mid, status = row["match_id"], row["status"]
            gz = RAW_DIR / f"{mid}.json.gz"
            if not gz.exists():
                print(f"MISSING .json.gz   {mid}  (status={status})")
                missing_gz += 1
                continue
            if status == "processed":
                pos = POSITIONS_DIR / f"{mid}.parquet"
                if not pos.exists():
                    print(f"MISSING positions  {mid}")
                    missing_pos += 1
                    continue
            ok += 1

        print(
            f"\nValidation: {ok} ok,  "
            f"{missing_gz} missing .json.gz,  "
            f"{missing_pos} missing positions parquet"
        )

    def events(self, match_id: str):
        """
        Print event type counts from a match's raw telemetry file.

        Args:
            match_id: The match UUID.
        """
        gz = RAW_DIR / f"{match_id}.json.gz"
        if not gz.exists():
            print(f"File not found: {gz}")
            return

        with gzip.open(gz, "rt", encoding="utf-8") as f:
            events = json.load(f)

        counts = Counter(e.get("_T") for e in events)
        print(f"\nMatch {match_id}  —  {len(events):,} total events\n")
        print(f"  {'Event type':<40} {'Count':>6}")
        print("  " + "-" * 48)
        for name, n in counts.most_common():
            print(f"  {name:<40} {n:>6,}")
        print()

    def sample_event(self, match_id: str, event_type: str):
        """
        Print the first example of an event type from a match's raw telemetry.

        Args:
            match_id:   The match UUID.
            event_type: e.g. LogPlayerRevive
        """
        gz = RAW_DIR / f"{match_id}.json.gz"
        if not gz.exists():
            print(f"File not found: {gz}")
            return

        with gzip.open(gz, "rt", encoding="utf-8") as f:
            events = json.load(f)

        for e in events:
            if e.get("_T") == event_type:
                print(json.dumps(e, indent=2))
                return

        print(f"No event of type '{event_type}' found in this match.")

    def parquet_head(self, table: str, n: int = 5):
        """
        Print the first N rows of a processed parquet table.

        Args:
            table: One of: matches, roster, knocks, revives, kills, game_state
            n:     Rows to show (default: 5).
        """
        available = [p.stem for p in PROCESSED_DIR.glob("*.parquet")]
        df = read_parquet(table)
        if df.empty:
            print(f"Table '{table}' not found or empty.")
            if available:
                print(f"Available tables: {available}")
            return

        pd.set_option("display.max_columns", None)
        pd.set_option("display.width", 140)
        pd.set_option("display.max_colwidth", 30)
        print(f"\n{table}.parquet  —  {len(df):,} rows × {len(df.columns)} columns\n")
        print(df.head(n).to_string(index=False))
        print()
