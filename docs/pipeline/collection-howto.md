# Collection How-To

Everything you need to run the data collection pipeline and inspect its output.

---

## Setup

```bash
pip install requests pyarrow pandas fire python-dotenv
```

Your `.env` file (already exists at project root):
```
PUBG_API_KEY=eyJ0eXAi...
```

The script reads this automatically on startup.

---

## File layout produced

```
data/
  state/
    collection.db                   ← SQLite job queue + status tracking
  raw/
    telemetry/
      {matchId}.json.gz             ← compressed raw telemetry (~4-8 MB each)
  processed/
    matches.parquet                 ← one row per match (metadata)
    roster.parquet                  ← one row per player-match
    knocks.parquet                  ← LogPlayerMakeGroggy events
    revives.parquet                 ← LogPlayerRevive events
    kills.parquet                   ← LogPlayerKillV2 events
    game_state.parquet              ← LogGameStatePeriodic events (zone state)
    positions/
      {matchId}.parquet             ← LogPlayerPosition per match (kept separate — large)
```

---

## Running the full pipeline

The simplest path — runs all four phases end to end:

```bash
python collect.py collect all
```

Or run each phase individually (recommended so you can monitor progress):

```bash
# Phase 1 — discover match IDs (14 API calls, one per day of history)
python collect.py collect samples

# Phase 2 — fetch match metadata, filter to official squad matches
python collect.py collect matches

# Phase 3 — download raw telemetry JSON from CDN (free, parallel)
python collect.py collect telemetry

# Phase 4 — parse telemetry and write parquet tables
python collect.py collect process
```

Each phase is **safe to re-run** — it picks up where it left off using the SQLite state.  
If the script is interrupted, just run the same command again.

---

## Phase details and flags

### `collect samples`

Calls the PUBG samples endpoint once for each of the last 14 days.  
Adds ~7,000 match IDs to the SQLite queue. Takes ~90 seconds (14 rate-limited API calls).

```bash
python collect.py collect samples
```

You can run this again to get fresh random draws from the same date windows.
Duplicate IDs are silently ignored (`INSERT OR IGNORE`).

---

### `collect matches [--limit N]`

Fetches match metadata for every `pending_meta` match.  
Skips non-`official` matches and non-`squad` game modes automatically.  
Takes ~10 minutes per 100 matches (rate-limited to 10 req/min).

```bash
# fetch all pending
python collect.py collect matches

# test with just 20 matches first
python collect.py collect matches --limit 20
```

---

### `collect telemetry [--workers N] [--limit N]`

Downloads `.json.gz` telemetry files from the public CDN.  
**No rate limit** — downloads run in parallel. 4 workers by default.

```bash
# default (4 parallel downloads)
python collect.py collect telemetry

# faster with more workers
python collect.py collect telemetry --workers 8

# test with just 5 files
python collect.py collect telemetry --limit 5
```

Matches with fewer than 5 real human players are automatically marked `skipped`.

---

### `collect process`

Reads every `telem_fetched` `.json.gz` and writes the parquet tables.  
No network calls. Can be run while `collect telemetry` is still running in another terminal.

```bash
python collect.py collect process
```

---

## Checking progress

### `debug status`

Overview of the queue — how many matches are in each state:

```bash
python collect.py debug status
```

Example output:
```
Status                    Count      %
────────────────────────────────────────
  skipped               4,821    67.1%
  pending_meta          1,200    16.7%
  processed               500     7.0%
  pending_telem           350     4.9%
  telem_fetched           288     4.0%
  error                    18     0.3%
────────────────────────────────────────
  TOTAL                 7,177

Recent samples calls:
  2026-06-29  returned= 513  new= 513  at=2026-06-30T10:14:22
  2026-06-28  returned= 513  new= 511  at=2026-06-30T10:14:29
  ...
```

---

### `debug inspect <match_id>`

Everything stored about one match, plus file existence checks:

```bash
python collect.py debug inspect 592e8246-405a-4449-b643-2e0c0a96d820
```

Example output:
```
Match: 592e8246-405a-4449-b643-2e0c0a96d820
────────────────────────────────────────────────────────────
  match_id                 592e8246-405a-4449-b643-2e0c0a96d820
  status                   processed
  match_type               official
  game_mode                squad
  map_name                 Baltic_Main
  duration                 1823
  created_at               2026-06-28T21:14:07Z
  num_real_players         24
  telemetry_url            https://telemetry-cdn.pubg.com/...
  meta_fetched_at          2026-06-30T10:22:14...
  telem_fetched_at         2026-06-30T10:25:01...
  processed_at             2026-06-30T10:31:44...
  error                    None

  raw .json.gz             exists  (5.2 MB)
  positions parquet        exists  (7,103 rows)
  knocks parquet           61 rows for this match
  revives parquet          8 rows for this match
  kills parquet            89 rows for this match
  roster parquet           100 rows for this match
  game_state parquet       135 rows for this match
```

---

### `debug validate`

Checks that every fetched/processed match has its expected files on disk:

```bash
python collect.py debug validate
```

```
Validation: 487 ok,  0 missing .json.gz,  0 missing positions parquet
```

---

### `debug events <match_id>`

Event type breakdown from a raw `.json.gz` file:

```bash
python collect.py debug events 592e8246-405a-4449-b643-2e0c0a96d820
```

```
Match 592e8246-...  —  26,299 total events

  Event type                               Count
  ────────────────────────────────────────────────
  LogPlayerPosition                         6,974
  LogHeal                                   5,241
  LogPlayerTakeDamage                       4,188
  LogPlayerMakeGroggy                          76
  LogPlayerKillV2                              97
  LogPlayerRevive                               4
  ...
```

---

### `debug sample_event <match_id> <event_type>`

Print the first example of any event type, useful for schema exploration:

```bash
python collect.py debug sample_event 592e8246-... LogPlayerRevive
python collect.py debug sample_event 592e8246-... LogPlayerMakeGroggy
python collect.py debug sample_event 592e8246-... LogGameStatePeriodic
```

---

### `debug parquet_head <table> [--n N]`

Preview the first rows of any processed parquet table:

```bash
python collect.py debug parquet_head knocks
python collect.py debug parquet_head revives
python collect.py debug parquet_head matches --n 10

# available tables: matches, roster, knocks, revives, kills, game_state
```

---

## Typical first run (recommended sequence)

```bash
# 1. Seed the queue with 14 days of match IDs (~90 seconds)
python collect.py collect samples

# 2. Check what we got
python collect.py debug status

# 3. Test metadata fetch on a small batch before committing
python collect.py collect matches --limit 20
python collect.py debug status

# 4. Run the full metadata fetch (will take ~12 hours for ~7000 matches)
#    Leave running overnight, or use --limit to run in batches
python collect.py collect matches

# 5. Download telemetry for all queued matches
python collect.py collect telemetry --workers 8

# 6. Parse into parquet
python collect.py collect process

# 7. Verify everything looks right
python collect.py debug validate
python collect.py debug parquet_head knocks
python collect.py debug parquet_head revives
```

---

## Status reference

| Status | Meaning |
|--------|---------|
| `pending_meta` | Match ID discovered, metadata not yet fetched |
| `skipped` | Not an official squad match, or too few real players |
| `pending_telem` | Metadata fetched, telemetry not yet downloaded |
| `telem_fetched` | Telemetry downloaded, not yet processed to parquet |
| `processed` | Fully done — parquet tables written |
| (has `error`) | Last attempt failed; will retry on next run |

---

## Rate limits

- **API calls** (samples + match metadata): 10 per minute — enforced automatically
- **Telemetry CDN**: no limit — downloaded in parallel with `--workers`
- **Rough throughput**: ~600 match metadata calls/hour → ~240 usable official squad matches/hour after filtering
- **With 1 API key, full 14-day sample**: expect ~4–6 hours for metadata, then 1–2 hours for telemetry downloads
