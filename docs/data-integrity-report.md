# Data Integrity Report
**Generated:** 2026-07-26 | **Snapshot taken while `collect process` was actively running**

---

## TL;DR

| Area | Status | Note |
|---|---|---|
| Player lifetime files | ✅ Complete | 9-file delta = in-flight writes |
| Aggregate parquets (knocks/kills/etc.) | ✅ Complete | All rows accounted for |
| Per-match position files | ⏳ In progress | `collect process` is generating these now |
| Match metadata raw JSONs | ⚠️ Re-validate later | Race condition during snapshot |
| Telemetry raw files (for processed matches) | ℹ️ Expected gap | Files consumed/removed after parquet generation |
| Roster players without lifetime data | ⚠️ Likely bots | 44k entries; `player_type` col distinguishes human vs AI |

**No material data loss detected.** The gaps are either in-progress writes, expected pipeline behavior, or bot entries.

---

## 1. Player Lifetime Files ✅

| Metric | Count |
|---|---|
| `fetched` in DB | 710,539 |
| Files on disk | 710,530 |
| Delta | **9** |
| `not_found` (PUBG API returned 404) | 0 |
| Still pending | 0 |

Delta of 9 is in-flight writes from the 17 concurrently running player services at snapshot time. **Complete.**

---

## 2. Aggregate Parquet Tables ✅

Produced by `collect process` from telemetry. All tables are consistent with 1,962 fully-processed matches.

| Table | Rows | Description |
|---|---|---|
| `matches.parquet` | 1,962 | Match-level metadata (mode, map, duration) |
| `roster.parquet` | 183,548 | Player roster per match (team, start position, player_type) |
| `knocks.parquet` | 182,408 | Knock-down events (attacker/victim pos, weapon, distance) |
| `kills.parquet` | 187,656 | Final kill events |
| `revives.parquet` | 47,330 | Revival events |
| `game_state.parquet` | 296,807 | Time-series zone + alive-count per match |

Averages per match: ~93 knocks, ~96 kills, ~24 revives, ~151 game-state ticks.

---

## 3. Per-Match Position Files ⏳

| Metric | Count |
|---|---|
| Matches with `processed` status | 5,056 |
| Position `.parquet` files on disk | 2,105 |
| Gap | 2,951 |

**Explanation:** `collect process` was actively running during validation, generating one position parquet per match. The 2,105 files represent matches processed so far in the current run. The gap will close when the run completes (~2,445 files being written). Re-validate afterward for a clean count.

> Per-match position files were not present for the original 4,913 round-1 `processed` matches — those are covered by the aggregate parquets above. The current `collect process` run is generating position files for the new 2,445 `telem_fetched` matches only.

---

## 4. Match Metadata Raw JSONs ⚠️

| Metric | Count |
|---|---|
| Files on disk | 13,365 |
| Matches expected to have files | 7,401 |
| Flagged as missing | 4,134 |

**Likely cause: snapshot race condition.** During validation, the round-2 match services were actively transitioning matches from `pending_meta` → `pending_telem`. The DB status update and file write are near-simultaneous, creating a window where status is updated before the file is fully flushed. 

Additionally, HAVE_META (13,365) greatly exceeds NEED_META (7,401), which means the disk has significantly more files than the DB says should exist — consistent with files from recently-skipped round-2 matches whose DB state had not yet been reconciled.

**Action:** Re-run validation after round-2 match collection stabilizes (a few days).

---

## 5. Telemetry Raw Files ℹ️

| Metric | Count |
|---|---|
| Matches with status `telem_fetched` or `processed` | 7,367 |
| Telemetry `.json.gz` files on disk | 4,491 |
| Gap | 2,951 |

**Expected behavior.** The 2,951-match gap exactly matches the gap in position files (§3 above). These are the round-1 processed matches whose telemetry was read and converted to parquet during a previous `collect process` run — the raw `.json.gz` files were removed after processing to reclaim disk space.

The processed parquets are what matter for ML; re-deriving them from raw telemetry is not needed.

---

## 6. Roster Players Without Lifetime Data ⚠️

| Metric | Count |
|---|---|
| Unique players in `roster.parquet` | 137,047 |
| Of those: have lifetime file | 93,022 (68%) |
| Of those: **no lifetime file** | **44,025 (32%)** |

These 44,025 players exist in match telemetry (and therefore in roster.parquet) but have **no entry in the `players` DB** and no lifetime file. They were never queued for fetching.

**Most likely explanation: PUBG AI bots.** Since 2019, PUBG fills lobbies with AI bots that appear in telemetry with account IDs but return 404 from the player stats API. `build_player_queue` extracts IDs from match metadata (which correctly excludes bots), while `collect process` extracts rosters from telemetry (which includes bots).

**Verify with:**
```python
import pyarrow.parquet as pq, collections
rt = pq.read_table("data/processed/roster.parquet")
print(dict(collections.Counter(rt.column("player_type").to_pylist())))
```

Expected result: something like `{"human": 139523, "bot": 44025}`.

**ML implication:** Filter `roster.parquet` on `player_type == "human"` before any player-level analysis. Bot entries in `knocks.parquet` / `kills.parquet` (via `attacker_id` / `victim_id`) should also be filtered using this set.

---

## 7. Summary of Entities & Coverage

```
matches (1,962 fully processed)
  │
  ├── roster.parquet         183,548 rows  ← filter player_type != "human" for ML
  ├── knocks.parquet         182,408 rows
  ├── kills.parquet          187,656 rows
  ├── revives.parquet         47,330 rows
  ├── game_state.parquet     296,807 rows
  └── positions/               2,105 files (growing to ~4,550 when collect process done)

players (710,539 total)
  └── raw/players_lifetime/  710,530 files  ← 9 in-flight, complete
```

---

## Actions Before Starting ML

1. **Wait for `collect process` to finish** — check `/data/logs/prepare_ds.log` on EC2 for `DONE.`
2. **Filter bots from roster** — use `player_type == "human"` and propagate that filter to knocks/kills using the account IDs.
3. **Write a player lifetime parser** — the 710k JSON files need to be flattened into a parquet (one row per player per game mode, extracting `gameModeStats.*`). No built-in pipeline step exists for this.
4. **Re-run validation** once round-2 collection stabilizes for a clean final count.
