"""
`collect` CLI namespace — the four pipeline phases.

Usage (from project root):
    python collect.py collect samples
    python collect.py collect matches [--limit N]
    python collect.py collect telemetry [--workers N] [--limit N]
    python collect.py collect process
    python collect.py collect all
"""

import gzip
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone

import pandas as pd
import requests

from .api import api_get, match_url, player_lifetime_url, player_url, samples_url
from ..config import (
    ALLOWED_GAME_MODES,
    MIN_REAL_PLAYERS,
    POSITIONS_DIR,
    RAW_DIR,
    RAW_MATCHES_DIR,
    RAW_PLAYERS_DIR,
    RAW_PLAYERS_MATCHES_DIR,
    get_api_headers,
)
from .db import claim_one, get_db
from ..parsing.parser import parse_match_meta, parse_telemetry
from ..storage import append_parquet


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _pad(i: int, total: int) -> str:
    w = len(str(total))
    return f"[{i:>{w}}/{total}]"


class Collect:
    """Fetch data from the PUBG API and CDN."""

    def samples(self, key: int = 1):
        """
        Call the samples endpoint for each of the last 13 days and add
        discovered match IDs to the queue. Safe to run multiple times —
        duplicate IDs are silently ignored.

        Args:
            key: API key index (1 = PUBG_API_KEY, 2 = PUBG_API_KEY_2, ...).
        """
        db = get_db()
        headers = get_api_headers(key)
        total_new = 0

        for days_ago in range(1, 14):
            window_dt = datetime.now(timezone.utc) - timedelta(days=days_ago)
            date_str = window_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            label = window_dt.strftime("%Y-%m-%d")
            print(f"Samples {label} (day -{days_ago}) ...", end=" ", flush=True)

            try:
                data = api_get(
                    samples_url(),
                    params={"filter[createdAt-start]": date_str},
                    headers=headers,
                )
                ids = [
                    m["id"] for m in data["data"]["relationships"]["matches"]["data"]
                ]
                new = 0
                for mid in ids:
                    cur = db.execute(
                        "INSERT OR IGNORE INTO matches (match_id, status) VALUES (?, 'pending_meta')",
                        (mid,),
                    )
                    new += cur.rowcount
                db.execute(
                    "INSERT INTO samples_calls "
                    "(date_window, called_at, match_ids_returned, new_ids_added) VALUES (?,?,?,?)",
                    (label, _now(), len(ids), new),
                )
                db.commit()
                total_new += new
                print(f"{len(ids)} returned, {new} new")
            except Exception as exc:
                print(f"ERROR: {exc}")

        print(f"\nTotal new match IDs added: {total_new:,}")

    def matches(self, key: int = 1, limit: int = None):
        """
        Fetch match metadata for queued IDs and save the full raw response.
        Claims one row at a time — safe to run as multiple parallel processes
        with different --key values.

        Args:
            key:   API key index (1 = PUBG_API_KEY, 2 = PUBG_API_KEY_2, ...).
            limit: Stop after this many API calls (default: unlimited).
        """
        db = get_db()
        headers = get_api_headers(key)
        RAW_MATCHES_DIR.mkdir(parents=True, exist_ok=True)

        pending = db.execute(
            "SELECT COUNT(*) FROM matches WHERE status='pending_meta'"
        ).fetchone()[0]

        if pending == 0:
            print("Queue is empty. Run:  python collect.py collect samples")
            return

        print(
            f"key={key}  pending={pending:,}  {'limit=' + str(limit) if limit else 'no limit'}\n"
        )

        fetched = skipped = errors = done = 0

        while True:
            if limit and done >= limit:
                break

            mid = claim_one("matches", "match_id", "pending_meta", "in_progress_meta")
            if mid is None:
                break

            print(f"  [{done + 1}] {mid}", end="  ", flush=True)

            try:
                data = api_get(match_url(mid), headers=headers)

                # Save raw response immediately — before any other work
                raw_path = RAW_MATCHES_DIR / f"{mid}.json.gz"
                if not raw_path.exists():
                    tmp = RAW_MATCHES_DIR / f"{mid}.json.gz.tmp.{mid[-8:]}"
                    with gzip.open(tmp, "wt", encoding="utf-8") as f:
                        json.dump(data, f)
                    tmp.rename(raw_path)

                attrs = data["data"]["attributes"]
                match_type = attrs.get("matchType", "")
                game_mode = attrs.get("gameMode", "")
                telem_url = next(
                    (
                        item["attributes"]["URL"]
                        for item in data.get("included", [])
                        if item["type"] == "asset"
                    ),
                    None,
                )
                common = (
                    match_type,
                    game_mode,
                    attrs.get("mapName"),
                    attrs.get("duration"),
                    attrs.get("createdAt"),
                    telem_url,
                    1 if attrs.get("isCustomMatch") else 0,
                    attrs.get("seasonState"),
                    attrs.get("shardId"),
                    attrs.get("titleId"),
                    _now(),
                    mid,
                )

                if match_type != "official" or game_mode not in ALLOWED_GAME_MODES:
                    db.execute(
                        """
                        UPDATE matches SET
                            status='skipped', claimed_at=NULL,
                            match_type=?, game_mode=?, map_name=?,
                            duration=?, created_at=?, telemetry_url=?,
                            is_custom_match=?, season_state=?, shard_id=?, title_id=?,
                            meta_fetched_at=?
                        WHERE match_id=?
                    """,
                        common,
                    )
                    db.commit()
                    print(f"skipped  ({match_type}/{game_mode})")
                    skipped += 1
                else:
                    db.execute(
                        """
                        UPDATE matches SET
                            status='pending_telem', claimed_at=NULL,
                            match_type=?, game_mode=?, map_name=?,
                            duration=?, created_at=?, telemetry_url=?,
                            is_custom_match=?, season_state=?, shard_id=?, title_id=?,
                            meta_fetched_at=?
                        WHERE match_id=?
                    """,
                        common,
                    )
                    db.commit()
                    print(f"queued   ({attrs.get('mapName')})")
                    fetched += 1

            except requests.HTTPError as exc:
                code = exc.response.status_code if exc.response is not None else "?"
                db.execute(
                    "UPDATE matches SET status='pending_meta', claimed_at=NULL, error=? WHERE match_id=?",
                    (f"HTTP {code}", mid),
                )
                db.commit()
                print(f"error    (HTTP {code})")
                errors += 1

            except Exception as exc:
                db.execute(
                    "UPDATE matches SET status='pending_meta', claimed_at=NULL, error=? WHERE match_id=?",
                    (str(exc)[:200], mid),
                )
                db.commit()
                print(f"error    ({exc})")
                errors += 1

            done += 1

        print(f"\nDone.  queued={fetched}  skipped={skipped}  errors={errors}")

    def parse_meta(self, limit: int = None):
        """
        Parse saved raw match JSON files into a participant stats parquet table.
        Covers all matches (queued, skipped, and processed alike).
        Safe to re-run — only touches matches without meta_parsed_at.

        Args:
            limit: Stop after this many files (default: unlimited).
        """
        db = get_db()

        rows = db.execute(
            "SELECT match_id FROM matches "
            "WHERE meta_parsed_at IS NULL AND status != 'pending_meta' "
            "ORDER BY rowid"
        ).fetchall()

        if not rows:
            print("Nothing to parse. Run:  python collect.py collect matches")
            return

        if limit:
            rows = rows[:limit]

        total = len(rows)
        errors = 0
        print(f"Parsing participant stats for {total:,} matches …\n")

        batches = []

        for i, row in enumerate(rows, 1):
            mid = row["match_id"]
            path = RAW_MATCHES_DIR / f"{mid}.json.gz"
            print(f"  {_pad(i, total)} {mid}", end="  ", flush=True)

            if not path.exists():
                print("MISSING FILE — skipping")
                errors += 1
                continue

            try:
                with gzip.open(path, "rt", encoding="utf-8") as f:
                    data = json.load(f)

                parsed = parse_match_meta(mid, data)
                if not parsed["participants"].empty:
                    batches.append(parsed["participants"])

                db.execute(
                    "UPDATE matches SET meta_parsed_at=? WHERE match_id=?",
                    (_now(), mid),
                )
                db.commit()
                print(f"ok  ({len(parsed['participants'])} participants)")

            except Exception as exc:
                db.execute(
                    "UPDATE matches SET error=? WHERE match_id=?", (str(exc)[:200], mid)
                )
                db.commit()
                print(f"error  ({exc})")
                errors += 1

        if batches:
            append_parquet("participants", pd.concat(batches, ignore_index=True))

        print(f"\nDone.  parsed={total - errors}  errors={errors}")

    def build_player_queue(self):
        """
        Scan raw match JSON files and upsert real player accountIds into the
        players queue. Only processes matches not yet scanned. Never downgrades
        a player whose data has already been fetched.

        Safe to re-run at any time — new matches picked up automatically.
        """
        db = get_db()

        rows = db.execute(
            "SELECT match_id FROM matches "
            "WHERE status != 'pending_meta' AND players_extracted_at IS NULL "
            "ORDER BY rowid"
        ).fetchall()

        if not rows:
            total_p = db.execute("SELECT COUNT(*) FROM players").fetchone()[0]
            print(f"No new match files to scan. Players in queue: {total_p:,}")
            return

        total = len(rows)
        new_total = 0
        errors = 0
        print(f"Scanning {total:,} match files for player accountIds ...")

        for i, row in enumerate(rows, 1):
            mid = row["match_id"]
            path = RAW_MATCHES_DIR / f"{mid}.json.gz"

            if not path.exists():
                # Raw file missing (match was skipped before raw-saving was added).
                # Mark scanned so we don't retry; nothing to extract.
                db.execute(
                    "UPDATE matches SET players_extracted_at=? WHERE match_id=?",
                    (_now(), mid),
                )
                db.commit()
                continue

            try:
                with gzip.open(path, "rt", encoding="utf-8") as f:
                    data = json.load(f)

                account_ids = {
                    item["attributes"]["stats"]["playerId"]
                    for item in data.get("included", [])
                    if item["type"] == "participant"
                    and item.get("attributes", {})
                    .get("stats", {})
                    .get("playerId", "")
                    .startswith("account.")
                }

                now = _now()
                added = 0
                for aid in account_ids:
                    cur = db.execute(
                        "INSERT OR IGNORE INTO players (account_id, status, discovered_at) "
                        "VALUES (?, 'pending_fetch', ?)",
                        (aid, now),
                    )
                    added += cur.rowcount

                db.execute(
                    "UPDATE matches SET players_extracted_at=? WHERE match_id=?",
                    (now, mid),
                )
                db.commit()
                new_total += added

            except Exception as exc:
                print(f"  {_pad(i, total)} {mid}  error: {exc}")
                errors += 1

            if i % 1000 == 0 or i == total:
                print(f"  {_pad(i, total)}  +{new_total:,} new players so far")

        total_players = db.execute("SELECT COUNT(*) FROM players").fetchone()[0]
        print(
            f"\nDone.  new_players={new_total:,}  errors={errors}  total_in_queue={total_players:,}"
        )

    def players(self, key: int = 1, limit: int = None):
        """
        Fetch lifetime stats for every player in the queue and save the raw
        response. Claims one row at a time — safe to run as multiple parallel
        processes with different --key values.

        Args:
            key:   API key index (1 = PUBG_API_KEY, 2 = PUBG_API_KEY_2, ...).
            limit: Stop after this many API calls (default: unlimited).
        """
        db = get_db()
        headers = get_api_headers(key)
        RAW_PLAYERS_DIR.mkdir(parents=True, exist_ok=True)

        pending = db.execute(
            "SELECT COUNT(*) FROM players WHERE status='pending_fetch'"
        ).fetchone()[0]

        if pending == 0:
            print(
                "Player queue is empty. Run:  python collect.py collect build_player_queue"
            )
            return

        print(
            f"key={key}  pending={pending:,}  {'limit=' + str(limit) if limit else 'no limit'}\n"
        )

        fetched = errors = done = 0

        while True:
            if limit and done >= limit:
                break

            account_id = claim_one(
                "players", "account_id", "pending_fetch", "in_progress", stale_minutes=5
            )
            if account_id is None:
                break

            print(f"  [{done + 1}] {account_id}", end="  ", flush=True)

            raw_path = RAW_PLAYERS_DIR / f"{account_id}.json.gz"

            # Skip if already on disk (e.g. re-run after a DB state reset)
            if raw_path.exists():
                db.execute(
                    "UPDATE players SET status='fetched', claimed_at=NULL, "
                    "lifetime_fetched_at=? WHERE account_id=?",
                    (_now(), account_id),
                )
                db.commit()
                print("already on disk — marked fetched")
                fetched += 1
                done += 1
                continue

            try:
                data = api_get(player_lifetime_url(account_id), headers=headers)

                # Save raw response immediately
                tmp = RAW_PLAYERS_DIR / f"{account_id}.json.gz.tmp"
                with gzip.open(tmp, "wt", encoding="utf-8") as f:
                    json.dump(data, f)
                tmp.rename(raw_path)

                db.execute(
                    "UPDATE players SET status='fetched', claimed_at=NULL, "
                    "lifetime_fetched_at=?, error=NULL WHERE account_id=?",
                    (_now(), account_id),
                )
                db.commit()
                print("ok")
                fetched += 1

            except requests.HTTPError as exc:
                code = exc.response.status_code if exc.response is not None else "?"
                # 404 = account deleted/not found — don't retry
                new_status = "not_found" if code == 404 else "pending_fetch"
                db.execute(
                    "UPDATE players SET status=?, claimed_at=NULL, error=? WHERE account_id=?",
                    (new_status, f"HTTP {code}", account_id),
                )
                db.commit()
                print(f"error  (HTTP {code})")
                errors += 1

            except Exception as exc:
                db.execute(
                    "UPDATE players SET status='pending_fetch', claimed_at=NULL, error=? WHERE account_id=?",
                    (str(exc)[:200], account_id),
                )
                db.commit()
                print(f"error  ({exc})")
                errors += 1

            done += 1

        print(f"\nDone.  fetched={fetched}  errors={errors}")

    def player_matches(self, key: int = 1, limit: int = None):
        """
        Fetch the recent match-history list for every player in the queue.
        Hits GET /players/{account_id} (not the lifetime/seasons endpoint).
        Raw responses are saved to data/raw/players_matches/ — lifetime data
        in data/raw/players_lifetime/ is never touched.

        Uses a separate matches_status column on the players table so this
        queue is completely independent of the lifetime fetch queue.

        Args:
            key:   API key index (1 = PUBG_API_KEY, 2 = PUBG_API_KEY_2, ...).
            limit: Stop after this many API calls (default: unlimited).
        """
        db = get_db()
        headers = get_api_headers(key)
        RAW_PLAYERS_MATCHES_DIR.mkdir(parents=True, exist_ok=True)

        pending = db.execute(
            "SELECT COUNT(*) FROM players WHERE matches_status='pending_fetch'"
        ).fetchone()[0]

        if pending == 0:
            print(
                "Player matches queue is empty. Run:  python collect.py collect build_player_queue"
            )
            return

        print(
            f"key={key}  pending={pending:,}  {'limit=' + str(limit) if limit else 'no limit'}\n"
        )

        fetched = errors = done = 0

        while True:
            if limit and done >= limit:
                break

            account_id = claim_one(
                "players",
                "account_id",
                "pending_fetch",
                "in_progress",
                stale_minutes=5,
                status_col="matches_status",
                claimed_at_col="matches_claimed_at",
            )
            if account_id is None:
                break

            print(f"  [{done + 1}] {account_id}", end="  ", flush=True)

            raw_path = RAW_PLAYERS_MATCHES_DIR / f"{account_id}.json.gz"

            if raw_path.exists():
                db.execute(
                    "UPDATE players SET matches_status='fetched', matches_claimed_at=NULL, "
                    "players_matches_fetched_at=? WHERE account_id=?",
                    (_now(), account_id),
                )
                db.commit()
                print("already on disk — marked fetched")
                fetched += 1
                done += 1
                continue

            try:
                data = api_get(player_url(account_id), headers=headers)

                tmp = RAW_PLAYERS_MATCHES_DIR / f"{account_id}.json.gz.tmp"
                with gzip.open(tmp, "wt", encoding="utf-8") as f:
                    json.dump(data, f)
                tmp.rename(raw_path)

                db.execute(
                    "UPDATE players SET matches_status='fetched', matches_claimed_at=NULL, "
                    "players_matches_fetched_at=?, matches_error=NULL WHERE account_id=?",
                    (_now(), account_id),
                )
                db.commit()
                print("ok")
                fetched += 1

            except requests.HTTPError as exc:
                code = exc.response.status_code if exc.response is not None else "?"
                new_status = "not_found" if code == 404 else "pending_fetch"
                db.execute(
                    "UPDATE players SET matches_status=?, matches_claimed_at=NULL, matches_error=? WHERE account_id=?",
                    (new_status, f"HTTP {code}", account_id),
                )
                db.commit()
                print(f"error  (HTTP {code})")
                errors += 1

            except Exception as exc:
                db.execute(
                    "UPDATE players SET matches_status='pending_fetch', matches_claimed_at=NULL, matches_error=? WHERE account_id=?",
                    (str(exc)[:200], account_id),
                )
                db.commit()
                print(f"error  ({exc})")
                errors += 1

            done += 1

        print(f"\nDone.  fetched={fetched}  errors={errors}")

    def telemetry(self, workers: int = 4, limit: int = None):
        """
        Download telemetry JSON files from the CDN (parallel, no rate limit).
        Claims rows one at a time — safe to run as multiple parallel processes.

        Args:
            workers: Thread pool size per process (default: 4).
            limit:   Max downloads this run (default: unlimited).
        """
        db = get_db()
        RAW_DIR.mkdir(parents=True, exist_ok=True)

        pending = db.execute(
            "SELECT COUNT(*) FROM matches WHERE status='pending_telem'"
        ).fetchone()[0]

        if pending == 0:
            print("Nothing to download. Run:  python collect.py collect matches")
            return

        print(
            f"pending={pending:,}  workers={workers}  {'limit=' + str(limit) if limit else 'no limit'}\n"
        )

        def _download(match_id: str, url: str):
            out = RAW_DIR / f"{match_id}.json.gz"
            tmp = RAW_DIR / f"{match_id}.json.gz.tmp.{match_id[-8:]}"
            r = requests.get(url, timeout=120)
            r.raise_for_status()
            events = r.json()
            # Save raw file immediately
            with gzip.open(tmp, "wt", encoding="utf-8") as f:
                json.dump(events, f)
            tmp.rename(out)
            num_real = sum(
                1
                for e in events
                if e.get("_T") == "LogMatchStart"
                for ch in e.get("characters", [])
                if ch["character"]["type"] == "user"
            )
            return match_id, num_real

        done = bot_skipped = errors = total_done = 0

        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures: dict = {}

            def _fill_pool():
                """Claim rows and submit to pool until workers are busy or queue empty."""
                while len(futures) < workers:
                    if limit and (total_done + len(futures)) >= limit:
                        break
                    row = claim_one(
                        "matches",
                        "match_id",
                        "pending_telem",
                        "in_progress_telem",
                        stale_minutes=10,
                    )
                    if row is None:
                        break
                    telem_url = db.execute(
                        "SELECT telemetry_url FROM matches WHERE match_id=?", (row,)
                    ).fetchone()["telemetry_url"]
                    futures[pool.submit(_download, row, telem_url)] = row

            _fill_pool()

            while futures:
                fut = next(as_completed(futures))
                mid = futures.pop(fut)
                total_done += 1
                try:
                    mid, num_real = fut.result()
                    now = _now()
                    if num_real < MIN_REAL_PLAYERS:
                        db.execute(
                            "UPDATE matches SET status='skipped', claimed_at=NULL, "
                            "num_real_players=?, telem_fetched_at=? WHERE match_id=?",
                            (num_real, now, mid),
                        )
                        db.commit()
                        print(
                            f"  [{total_done}] {mid}  skipped  ({num_real} real players)"
                        )
                        bot_skipped += 1
                    else:
                        db.execute(
                            "UPDATE matches SET status='telem_fetched', claimed_at=NULL, "
                            "num_real_players=?, telem_fetched_at=? WHERE match_id=?",
                            (num_real, now, mid),
                        )
                        db.commit()
                        print(f"  [{total_done}] {mid}  ok  ({num_real} real players)")
                        done += 1
                except requests.HTTPError as exc:
                    code = exc.response.status_code if exc.response is not None else 0
                    if code == 403:
                        # CDN URL has expired — mark skipped so we never retry it
                        db.execute(
                            "UPDATE matches SET status='skipped', claimed_at=NULL, error='CDN 403 - URL expired' WHERE match_id=?",
                            (mid,),
                        )
                        db.commit()
                        print(f"  [{total_done}] {mid}  skipped  (CDN URL expired)")
                        bot_skipped += 1
                    else:
                        db.execute(
                            "UPDATE matches SET status='pending_telem', claimed_at=NULL, error=? WHERE match_id=?",
                            (f"HTTP {code}", mid),
                        )
                        db.commit()
                        print(f"  [{total_done}] {mid}  error  (HTTP {code})")
                        errors += 1
                except Exception as exc:
                    db.execute(
                        "UPDATE matches SET status='pending_telem', claimed_at=NULL, error=? WHERE match_id=?",
                        (str(exc)[:200], mid),
                    )
                    db.commit()
                    print(f"  [{total_done}] {mid}  error  ({exc})")
                    errors += 1

                _fill_pool()  # keep the pool topped up

        print(
            f"\nDone.  downloaded={done}  skipped(bots)={bot_skipped}  errors={errors}"
        )

    def process(self):
        """
        Parse raw .json.gz telemetry and write processed parquet tables.
        Makes no API calls. Safe to re-run — only touches unprocessed matches.
        """
        db = get_db()
        POSITIONS_DIR.mkdir(parents=True, exist_ok=True)

        rows = db.execute(
            "SELECT match_id FROM matches WHERE status='telem_fetched' ORDER BY rowid"
        ).fetchall()

        if not rows:
            print("Nothing to process. Run:  python collect.py collect telemetry")
            return

        total = len(rows)
        errors = 0
        print(f"Processing {total:,} telemetry files …\n")

        all_matches = []
        batches = {
            k: [] for k in ("roster", "knocks", "revives", "kills", "game_state")
        }

        for i, row in enumerate(rows, 1):
            mid = row["match_id"]
            path = RAW_DIR / f"{mid}.json.gz"
            print(f"  {_pad(i, total)} {mid}", end="  ", flush=True)

            if not path.exists():
                print("MISSING FILE — skipping")
                errors += 1
                continue

            try:
                with gzip.open(path, "rt", encoding="utf-8") as f:
                    events = json.load(f)

                parsed = parse_telemetry(mid, events)
                meta = db.execute(
                    "SELECT * FROM matches WHERE match_id=?", (mid,)
                ).fetchone()

                all_matches.append(
                    {
                        "match_id": mid,
                        "match_type": meta["match_type"],
                        "game_mode": meta["game_mode"],
                        "map_name": meta["map_name"],
                        "duration": meta["duration"],
                        "created_at": meta["created_at"],
                        "num_real_players": parsed["num_real_players"],
                    }
                )

                for key in batches:
                    if not parsed[key].empty:
                        batches[key].append(parsed[key])

                if not parsed["positions"].empty:
                    parsed["positions"].to_parquet(
                        POSITIONS_DIR / f"{mid}.parquet", index=False
                    )

                db.execute(
                    "UPDATE matches SET status='processed', processed_at=? WHERE match_id=?",
                    (_now(), mid),
                )
                db.commit()
                print(
                    f"ok  ({len(parsed['knocks'])} knocks, "
                    f"{len(parsed['revives'])} revives, "
                    f"{len(parsed['positions'])} positions)"
                )

            except Exception as exc:
                db.execute(
                    "UPDATE matches SET error=? WHERE match_id=?", (str(exc)[:200], mid)
                )
                db.commit()
                print(f"error  ({exc})")
                errors += 1

        if all_matches:
            append_parquet("matches", pd.DataFrame(all_matches))
        for key, frames in batches.items():
            if frames:
                append_parquet(key, pd.concat(frames, ignore_index=True))

        print(f"\nDone.  processed={total - errors}  errors={errors}")

    def all(self):
        """Run the full pipeline: samples → matches → build_player_queue → telemetry → process."""
        for label, fn in [
            ("Phase 1 — Samples", self.samples),
            ("Phase 2 — Match metadata", self.matches),
            ("Phase 3 — Player queue", self.build_player_queue),
            ("Phase 4 — Telemetry downloads", self.telemetry),
            ("Phase 5 — Process to parquet", self.process),
        ]:
            print("=" * 60)
            print(label)
            print("=" * 60)
            fn()
            print()
        print("All done.")
