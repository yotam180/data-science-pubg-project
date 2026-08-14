"""
The sqlite3 database represents the collection state
"""

import sqlite3
from datetime import datetime, timedelta, timezone

from ..config import STATE_DB


def _utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def claim_one(
    table: str,
    id_col: str,
    pending_status: str,
    in_progress_status: str,
    stale_minutes: int = 5,
    status_col: str = "status",
    claimed_at_col: str = "claimed_at",
):
    """
    Atomically claim one row for processing. Safe across concurrent processes.

    Uses BEGIN IMMEDIATE to acquire a write lock before the SELECT, so two
    processes racing on the same queue never claim the same row.

    Returns the claimed id value, or None if the queue is empty.
    Stale in-progress rows (crashed workers) are re-claimed after stale_minutes.

    status_col / claimed_at_col allow driving a secondary queue on the same
    table (e.g. matches_status / matches_claimed_at on the players table).
    """
    stale = (datetime.now(timezone.utc) - timedelta(minutes=stale_minutes)).isoformat()
    now = _utcnow()

    # isolation_level=None = autocommit; we drive the transaction manually.
    conn = sqlite3.connect(STATE_DB, isolation_level=None)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute(
            f"""
            SELECT {id_col} FROM {table}
            WHERE  {status_col} = ?
                OR ({status_col} = ? AND {claimed_at_col} < ?)
            ORDER  BY rowid
            LIMIT  1
        """,
            (pending_status, in_progress_status, stale),
        ).fetchone()
        if row:
            conn.execute(
                f"""
                UPDATE {table}
                SET    {status_col} = ?, {claimed_at_col} = ?
                WHERE  {id_col} = ?
            """,
                (in_progress_status, now, row[id_col]),
            )
        conn.execute("COMMIT")
        return row[id_col] if row else None
    except Exception:
        try:
            conn.execute("ROLLBACK")
        except Exception:
            pass
        raise
    finally:
        conn.close()


def get_db() -> sqlite3.Connection:
    """Return a WAL-mode connection to the state DB, creating tables if needed."""
    STATE_DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(STATE_DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS matches (
            match_id            TEXT PRIMARY KEY,
            status              TEXT NOT NULL DEFAULT 'pending_meta',
            match_type          TEXT,
            game_mode           TEXT,
            map_name            TEXT,
            duration            INTEGER,
            created_at          TEXT,
            num_real_players    INTEGER,
            telemetry_url       TEXT,
            is_custom_match     INTEGER,
            season_state        TEXT,
            shard_id            TEXT,
            title_id            TEXT,
            meta_fetched_at     TEXT,
            meta_parsed_at      TEXT,
            telem_fetched_at    TEXT,
            processed_at        TEXT,
            error               TEXT
        )
    """)
    # Migration: add columns that didn't exist in older schema versions
    for col_def in [
        "is_custom_match INTEGER",
        "season_state TEXT",
        "shard_id TEXT",
        "title_id TEXT",
        "meta_parsed_at TEXT",
        "players_extracted_at TEXT",
        "claimed_at TEXT",
    ]:
        try:
            conn.execute(f"ALTER TABLE matches ADD COLUMN {col_def}")
        except sqlite3.OperationalError:
            pass
    conn.execute("""
        CREATE TABLE IF NOT EXISTS samples_calls (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            date_window         TEXT,
            called_at           TEXT,
            match_ids_returned  INTEGER,
            new_ids_added       INTEGER
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS players (
            account_id          TEXT PRIMARY KEY,
            status              TEXT NOT NULL DEFAULT 'pending_fetch',
            discovered_at       TEXT,
            claimed_at          TEXT,
            lifetime_fetched_at TEXT,
            error               TEXT
        )
    """)
    # Migration: add columns that didn't exist in older players schema
    for col_def in [
        "claimed_at TEXT",
        "error TEXT",
        "matches_status TEXT NOT NULL DEFAULT 'pending_fetch'",
        "matches_claimed_at TEXT",
        "players_matches_fetched_at TEXT",
        "matches_error TEXT",
    ]:
        try:
            conn.execute(f"ALTER TABLE players ADD COLUMN {col_def}")
        except sqlite3.OperationalError:
            pass
    conn.commit()
    return conn
