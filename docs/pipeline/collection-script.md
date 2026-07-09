# Collection Script Plan

Single Python script (`collect.py`) at the project root that handles everything:
samples discovery → match metadata → telemetry download → parquet processing.
CLI via `python fire` with two top-level namespaces: `collect` and `debug`.

---

## File Layout

```
collect.py                          ← the script
.env                                ← PUBG_API_KEY
data/
  state/
    collection.db                   ← SQLite: job queue + state
  raw/
    telemetry/
      {matchId}.json.gz             ← compressed raw telemetry, source of truth
  processed/
    matches.parquet                 ← one row per match (metadata)
    roster.parquet                  ← one row per player-match
    knocks.parquet                  ← LogPlayerMakeGroggy
    revives.parquet                 ← LogPlayerRevive
    kills.parquet                   ← LogPlayerKillV2
    game_state.parquet              ← LogGameStatePeriodic
    positions/
      {matchId}.parquet             ← LogPlayerPosition per-match (too large for one file)
```

---

## SQLite Schema (`data/state/collection.db`)

### `matches` table

| Column | Type | Notes |
|--------|------|-------|
| `match_id` | TEXT PK | UUID from samples endpoint |
| `status` | TEXT | `pending_meta` → `skipped` / `pending_telem` → `telem_fetched` → `processed` |
| `match_type` | TEXT | `official`, `airoyale`, etc. Null until meta fetched |
| `game_mode` | TEXT | `squad`, `duo`, etc. Null until meta fetched |
| `map_name` | TEXT | Null until meta fetched |
| `duration` | INTEGER | Seconds. Null until meta fetched |
| `created_at` | TEXT | ISO8601 from API. Null until meta fetched |
| `num_real_players` | INTEGER | Count of `type=="user"` in roster. Null until telem fetched |
| `telemetry_url` | TEXT | CDN URL. Null until meta fetched |
| `meta_fetched_at` | TEXT | ISO8601 timestamp |
| `telem_fetched_at` | TEXT | ISO8601 timestamp |
| `processed_at` | TEXT | ISO8601 timestamp |
| `error` | TEXT | Last error message if any |

### `samples_calls` table

Tracks which date windows have been called, to avoid redundant work and support
calling the same window multiple times (for fresh random draws).

| Column | Type | Notes |
|--------|------|-------|
| `id` | INTEGER PK autoincrement | |
| `date_window` | TEXT | `2026-06-28` (the `createdAt-start` date used) |
| `called_at` | TEXT | ISO8601 |
| `match_ids_returned` | INTEGER | How many IDs came back |
| `new_ids_added` | INTEGER | How many were new (not already in matches table) |

---

## Collection Pipeline

### Phase 1 — `collect samples`

For each of the last 14 days (yesterday back to 14 days ago):
1. Build the ISO8601 timestamp for that day at 00:00:00Z
2. `GET /shards/steam/samples?filter[createdAt-start]={date}`
3. Insert each returned match ID into `matches` with `status='pending_meta'` (ignore conflicts — `INSERT OR IGNORE`)
4. Log the call in `samples_calls`
5. Sleep 6s (rate limit)

This costs 14 API calls, adds up to ~7,182 match IDs to the queue.

**Repeat calls:** Can call `collect samples` again to get fresh random draws from the same windows.
Each repeat call will find many IDs already in the DB (ignored) and some new ones.

### Phase 2 — `collect matches`

Loop over rows with `status='pending_meta'`:
1. `GET /shards/steam/matches/{match_id}`
2. On HTTP 404 or rate limit error: update `error`, leave as `pending_meta` for retry
3. On success:
   - If `match_type != 'official'` OR `game_mode` not in `('squad', 'squad-fpp')`:
     set `status='skipped'`
   - Else: update all meta columns, set `status='pending_telem'`
4. Sleep 6s (rate limit)

**`--limit N`** flag: stop after N match API calls (useful for testing or partial runs).

### Phase 3 — `collect telemetry`

Telemetry downloads are free CDN calls — no rate limit, run in a `ThreadPoolExecutor`.

Loop over rows with `status='pending_telem'`:
1. Submit `(match_id, telemetry_url)` to thread pool (4 workers by default, `--workers N`)
2. Each worker:
   a. `GET {telemetry_url}` (no auth header)
   b. Write `data/raw/telemetry/{match_id}.json.gz` (compress on write with `gzip.open`)
   c. Parse `LogMatchStart` to count real players (`type == "user"`)
   d. Update `num_real_players`, `telem_fetched_at`, `status='telem_fetched'`
3. If download fails: update `error`, leave as `pending_telem`

**Filter after download:** If `num_real_players < 5`, set `status='skipped'` (too bot-heavy to be useful).

### Phase 4 — `collect process`

Reads raw gzipped telemetry files, writes parquet. Does not make any API calls.

For each match with `status='telem_fetched'`:
1. Load `data/raw/telemetry/{match_id}.json.gz`
2. Parse all events, route by `_T` field
3. Append rows to in-memory lists, flush to parquet when all events processed
4. Write `data/processed/positions/{match_id}.parquet` immediately (per-match, too large to batch)
5. Update `status='processed'`, `processed_at`

Parquet writes for the smaller tables (knocks, revives, etc.) are **appended** using
`pyarrow.parquet.write_to_dataset` with partitioning — so re-running only processes new matches.

### `collect all`

Runs phases 1 → 2 → 3 → 4 in sequence with default settings.

---

## Parquet Schemas

### `matches.parquet`
`match_id, match_type, game_mode, map_name, duration, created_at, num_real_players`

### `roster.parquet`
`match_id, account_id, name, team_id, player_type, start_x, start_y, start_z`

### `knocks.parquet`
`match_id, dbnoid, timestamp, attacker_id, attacker_team, attacker_x, attacker_y, attacker_z, victim_id, victim_team, victim_x, victim_y, victim_z, weapon, distance, damage_type`

### `revives.parquet`
`match_id, dbnoid, timestamp, reviver_id, reviver_team, reviver_x, reviver_y, reviver_z, victim_id, victim_x, victim_y, victim_z, used_trauma_bag`

### `kills.parquet`
`match_id, dbnoid, timestamp, killer_id, killer_team, victim_id, victim_team, victim_x, victim_y, victim_z, is_suicide, assist_account_ids`

### `game_state.parquet`
`match_id, timestamp, elapsed_time, num_alive_players, num_alive_teams, safety_zone_x, safety_zone_y, safety_zone_radius, poison_zone_radius`

### `positions/{matchId}.parquet`
`timestamp, account_id, team_id, x, y, z, health, is_dbno, is_in_blue_zone, num_alive_players`

---

## Rate Limiting

Simple token bucket: track `last_request_time`, sleep `max(0, 6.0 - elapsed)` before each API call.
This guarantees ≤10 req/min without any external library.

For collections that mix samples + match calls: each call through the same rate limiter.
Telemetry downloads bypass it entirely (CDN, no limit).

---

## CLI Commands

Using `python-fire`. Run as `python collect.py <command> [flags]`.

### Collection commands

```
python collect.py collect.samples
    # Calls samples for all 14 date windows. Adds match IDs to queue.
    # Idempotent — safe to run multiple times.

python collect.py collect.matches
python collect.py collect.matches --limit 50
    # Fetch match metadata from the pending_meta queue.
    # --limit: stop after N API calls (default: unlimited)

python collect.py collect.telemetry
python collect.py collect.telemetry --workers 8
    # Download telemetry for pending_telem matches.
    # --workers: thread pool size (default: 4)

python collect.py collect.process
    # Parse raw telemetry and write parquet files.
    # No API calls. Safe to re-run.

python collect.py collect.all
    # Run samples → matches → telemetry → process in sequence.
```

### Debug commands

```
python collect.py debug.status
    # Prints a table of row counts by status:
    #   pending_meta:  4,821
    #   skipped:       2,140
    #   pending_telem:   312
    #   telem_fetched:    88
    #   processed:       241

python collect.py debug.inspect <match_id>
    # Shows all columns for a match from SQLite.
    # Prints whether the .json.gz file exists and its size.
    # Prints whether the parquet rows exist for that match.

python collect.py debug.validate
    # For every match with status >= telem_fetched:
    #   checks that data/raw/telemetry/{match_id}.json.gz exists
    # For every match with status == processed:
    #   checks that data/processed/positions/{match_id}.parquet exists
    # Reports any mismatches.

python collect.py debug.events <match_id>
    # Reads the raw .json.gz for that match and prints event type counts.
    # Example output:
    #   LogPlayerPosition:    6974
    #   LogPlayerTakeDamage:  4188
    #   LogPlayerMakeGroggy:    76
    #   ...

python collect.py debug.sample_event <match_id> <event_type>
    # Prints the first example of that event type from a match, pretty-printed JSON.
    # e.g. python collect.py debug.sample_event abc123 LogPlayerRevive

python collect.py debug.parquet_head <table>
    # Prints the first 5 rows of a processed parquet table.
    # e.g. python collect.py debug.parquet_head knocks
    # e.g. python collect.py debug.parquet_head matches
```

---

## Dependencies

```
requests        # HTTP calls
pyarrow         # parquet read/write
pandas          # parquet display in debug commands
fire            # CLI
python-dotenv   # load .env
```

All standard, no special setup needed.

---

## What We're NOT doing in this script

- No player lifetime stats (Phase 2 of collection, separate script)
- No bystander feature computation (that's analysis, not collection)
- No deduplication across samples call repeats (SQLite `INSERT OR IGNORE` handles it)
- No retry logic beyond leaving `status` unchanged on error (re-running the command retries)
