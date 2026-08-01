# PUBG Dataset — Data Dictionary

Complete inventory of every table, file, and field in the dataset, with relations,
coverage numbers, and known quirks. Written as a neutral starting point for
formulating scientific questions — not specific to any one research angle.

---

## Dataset at a glance

| Item | Value |
|---|---|
| Matches collected | **2,951** squad, official, ≥ 5 real players |
| Date range | ~2-week rolling windows ending mid-2026 |
| DBNO knock episodes | **~277,816** total; ~269,000 usable (excluding direct kills) |
| Revives | **~73,212** (revive rate ≈ 29%) |
| Players seen across all matches | ~250,000 unique account IDs (not yet enriched) |
| Match duration (typical) | 1,200–1,600 s (~25 min) |
| Map | Predominantly `Tiger_Main` (Taego, 8 km × 8 km) |
| Coordinate units | Unreal Engine centimetres — divide by 100 for metres |

**Collection filters applied:** `matchType == "official"` AND `gameMode == "squad"` AND
at least 5 real players (type `"user"`, not `"user_ai"` bot). All other match types
(airoyale, training, custom) were downloaded but marked `skipped`.

---

## File layout

```
data/
├── state/
│   └── collection.db           ← SQLite — pipeline state (matches queue, players queue)
├── raw/
│   ├── matches/                ← One .json.gz per match (raw API response; ~5–20 KB each)
│   ├── telemetry/              ← One .json.gz per match (raw CDN events; ~15 MB each)
│   └── players_lifetime/       ← One .json.gz per player (raw API; Phase 2, not yet parsed)
└── processed/
    ├── matches.parquet         ← One row per processed match (7 fields)
    ├── participants.parquet    ← One row per player per match (28 aggregate stats from API)
    ├── roster.parquet          ← One row per player per match (from telemetry LogMatchStart)
    ├── knocks.parquet          ← One row per DBNO knock event
    ├── revives.parquet         ← One row per revive event
    ├── kills.parquet           ← One row per kill event
    ├── game_state.parquet      ← One row per ~10-second zone snapshot
    └── positions/
        └── <match_id>.parquet  ← One file per match; one row per position ping (~24 s cadence)
```

---

## Entity–relation overview

```
matches (parquet)
    │
    ├──< participants (parquet)      one match → many players (API aggregate stats)
    │       player_id ─────────────────────────────────────────────────┐
    │                                                                   │
    ├──< roster (parquet)            one match → up to 100 players      │
    │       account_id ─────────────────────────────────────────────────┘
    │       team_id ────── groups teammates within a match
    │
    ├──< knocks (parquet)            one match → ~94 knock events
    │       dbno_id ──────┬─────────────────────────────────────────────┐
    │                     │                                             │
    ├──< revives (parquet)│          one knock → zero or one revive     │
    │       dbno_id ──────┘ (join key)                                  │
    │                                                                   │
    ├──< kills (parquet)             one match → ~96 kills              │
    │       dbno_id ────────────────────────────────────────────────────┘
    │                       (null → direct kill, no DBNO episode)
    │
    ├──< game_state (parquet)        one match → ~135 zone snapshots
    │
    └──< positions/<match_id>.parquet  one match → ~6,000 position pings
```

**Key join:** `(match_id, dbno_id)` links a knock to its outcome (revive or kill).
Every knock either has a matching revive OR a matching kill (never both, never neither),
unless `dbno_id == -1` (see Quirks section).

**Player identity join:** `participants.player_id` == `roster.account_id`.
Both identify the same player but come from different data sources (API vs. telemetry).

---

## Tables

---

### SQLite: `matches` — pipeline state

`data/state/collection.db`, table `matches`

One row per match ID ever seen from the samples endpoint. The authoritative pipeline queue.

| Column | Type | Notes |
|---|---|---|
| `match_id` | TEXT PK | UUID like `a2582e7d-...` |
| `status` | TEXT | Pipeline stage (see below) |
| `match_type` | TEXT | `"official"`, `"airoyale"`, etc. Only `"official"` is processed. |
| `game_mode` | TEXT | `"squad"`, `"squad-fpp"`, `"duo"`, etc. Only `"squad"` is processed. |
| `map_name` | TEXT | e.g. `"Tiger_Main"` (Taego), `"Baltic_Main"` (Erangel) |
| `duration` | INTEGER | Match length in seconds |
| `created_at` | TEXT | ISO datetime (UTC) when the match was played |
| `num_real_players` | INTEGER | Count of `type == "user"` entries in LogMatchStart |
| `telemetry_url` | TEXT | CDN URL — expires after ~7 days; not reusable |
| `is_custom_match` | INTEGER | 0/1; always 0 in our filtered set |
| `season_state` | TEXT | Usually NULL |
| `shard_id` | TEXT | Always `"steam"` |
| `title_id` | TEXT | Always `"bluehole-pubg"` |
| `meta_fetched_at` | TEXT | When the match API call was made |
| `meta_parsed_at` | TEXT | When participants.parquet was written for this match |
| `telem_fetched_at` | TEXT | When the CDN file was downloaded |
| `processed_at` | TEXT | When parquet tables were written from telemetry |
| `players_extracted_at` | TEXT | When account IDs were scanned into the players queue |
| `claimed_at` | TEXT | Internal: worker lock timestamp (NULL when not claimed) |
| `error` | TEXT | Last error message (NULL if none) |

**Status lifecycle:**

```
pending_meta → (skipped | pending_telem) → telem_fetched → processed
```

- `pending_meta` — match ID known, metadata not yet fetched
- `skipped` — wrong match_type or game_mode, or too few real players, or CDN URL expired
- `pending_telem` — metadata OK; telemetry not yet downloaded
- `in_progress_meta` / `in_progress_telem` — currently being worked by a worker
- `telem_fetched` — telemetry on disk; not yet parsed to parquet
- `processed` — all parquet tables written

---

### SQLite: `players` — lifetime stats queue

`data/state/collection.db`, table `players`

One row per unique real-player account ID seen across all matches. Phase 2 enrichment
(fetch lifetime stats for each player) has not yet been run.

| Column | Type | Notes |
|---|---|---|
| `account_id` | TEXT PK | `"account.xxxxxxxxxxxxxxxx..."` |
| `status` | TEXT | `"pending_fetch"`, `"in_progress"`, `"fetched"`, `"not_found"` |
| `discovered_at` | TEXT | When account ID was first seen in a match file |
| `claimed_at` | TEXT | Worker lock timestamp |
| `lifetime_fetched_at` | TEXT | When raw lifetime JSON was saved (NULL until Phase 2) |
| `error` | TEXT | Last error (NULL if none) |

Raw files are saved to `data/raw/players_lifetime/<account_id>.json.gz` but have not
been parsed into a parquet table. See [Unparsed data](#unparsed-raw-data) below.

---

### SQLite: `samples_calls` — collection log

`data/state/collection.db`, table `samples_calls`

Audit log of samples API calls. Not needed for analysis.

| Column | Type | Notes |
|---|---|---|
| `id` | INTEGER | Auto-increment |
| `date_window` | TEXT | Date string like `"2026-07-10"` |
| `called_at` | TEXT | ISO datetime |
| `match_ids_returned` | INTEGER | Total IDs in the response (~513 per call) |
| `new_ids_added` | INTEGER | IDs not already in the queue |

---

### Parquet: `matches.parquet` — match summary

`data/processed/matches.parquet`

One row per processed match. Subset of the SQLite `matches` table; the analytical
copy. Does **not** include pipeline state columns.

| Column | Notes |
|---|---|
| `match_id` | UUID — join key to all other parquet tables |
| `match_type` | Always `"official"` in this file |
| `game_mode` | Always `"squad"` in this file |
| `map_name` | e.g. `"Tiger_Main"` |
| `duration` | Seconds |
| `created_at` | ISO datetime (UTC) |
| `num_real_players` | Count from telemetry (not the API count); typically 95–100 |

---

### Parquet: `participants.parquet` — per-player aggregate stats

`data/processed/participants.parquet`

One row per (player × match). Built from the PUBG match API response — these are the
end-of-match summary stats that PUBG computes server-side. Not derived from telemetry.
Covers all match types, not just `"official"` (the pipeline saves these before the
type filter is applied).

| Column | Notes |
|---|---|
| `match_id` | UUID |
| `participant_id` | Internal PUBG API ID for this player-in-match slot |
| `player_id` | Player account ID (`"account.xxx"`); joins to `roster.account_id` |
| `name` | Display name at time of match |
| `team_id` | Integer; groups squadmates |
| `rank` | Team placement (1 = winner) |
| `won` | Boolean |
| `kill_place` | Individual kill-count rank within the match |
| `win_place` | Individual placement rank (same as `rank` for squad) |
| `kills` | Kills by this player |
| `assists` | Kill assists |
| `dbnos` | Times this player knocked an opponent into DBNO |
| `revives` | Times this player revived a teammate |
| `damage_dealt` | Total damage dealt (float) |
| `headshot_kills` | |
| `kill_streaks` | Longest kill streak |
| `longest_kill` | Distance of longest kill in metres |
| `team_kills` | Friendly-fire kills |
| `road_kills` | Vehicle run-overs |
| `vehicle_destroys` | Vehicles destroyed |
| `time_survived` | Seconds survived |
| `walk_distance` | Metres walked |
| `ride_distance` | Metres in a vehicle |
| `swim_distance` | Metres swimming |
| `heals` | Healing items used |
| `boosts` | Boost items (energy drinks, painkillers) used |
| `weapons_acquired` | Weapons picked up |
| `death_type` | How the player died: `"killed"`, `"alive"` (survivor), etc. |

**Note:** `participants.revives` is an API-reported aggregate and may differ slightly
from counts derived from `revives.parquet`. Use the parquet tables for episode-level
analysis; use `participants` for individual-level tendencies (e.g. a player's general
reviving behaviour across career matches).

---

### Parquet: `roster.parquet` — match roster from telemetry

`data/processed/roster.parquet`

One row per player per match. Built from `LogMatchStart`. The primary source for:
- identifying real players vs. bots
- mapping account IDs to team IDs
- knowing each player's spawn position (approximate parachute start)

| Column | Notes |
|---|---|
| `match_id` | |
| `account_id` | `"account.xxx"` — primary player identifier across all telemetry tables |
| `name` | Display name |
| `team_id` | Integer; all members of a squad share the same `team_id` within a match |
| `player_type` | `"user"` = real player; `"user_ai"` = bot. **Always filter to `"user"`.** |
| `start_x` | X coordinate at match start (plane / parachute spawn point), cm |
| `start_y` | Y coordinate at match start, cm |
| `start_z` | Z coordinate at match start, cm |

**Teammate lookup:** to find all alive teammates of a victim at a given timestamp,
filter `roster` on `(match_id, team_id)`, exclude the victim, then subtract anyone
with a `kill_ts < knock_ts` in `kills.parquet`.

---

### Parquet: `knocks.parquet` — DBNO events

`data/processed/knocks.parquet`

One row per `LogPlayerMakeGroggy` event. The central table for bystander-effect
analysis. Each row represents one player going down.

| Column | Notes |
|---|---|
| `match_id` | |
| `dbno_id` | Integer — join key to `revives` and `kills`. `-1` = no dBNOId in raw event (see Quirks). |
| `timestamp` | ISO datetime string (UTC) — when the knock happened |
| `attacker_id` | Account ID of the player who knocked |
| `attacker_team` | Team ID of the attacker |
| `attacker_x/y/z` | Attacker position at moment of knock, cm |
| `victim_id` | Account ID of the player who was knocked |
| `victim_team` | Team ID of the victim — use to find teammates in `roster` |
| `victim_x/y/z` | Victim position at moment of knock, cm |
| `weapon` | Game asset name of weapon used, e.g. `"WeapAK47_C"`, `"WeapM416_C"` |
| `distance` | Attacker-to-victim distance in cm at the moment of the knock |
| `damage_type` | Damage category, e.g. `"Damage_Gun"`, `"Damage_BlueZone"` |

**Per-match averages:** ~94 knocks / match (median 97; range 39–143).

---

### Parquet: `revives.parquet` — revive events

`data/processed/revives.parquet`

One row per `LogPlayerRevive` event. A revive means a teammate completed the ~5 s
interaction to bring a downed player back.

| Column | Notes |
|---|---|
| `match_id` | |
| `dbno_id` | Join key — matches the `dbno_id` from the knock this revive resolves |
| `timestamp` | When the revive completed |
| `reviver_id` | Account ID of the teammate who performed the revive |
| `reviver_team` | |
| `reviver_x/y/z` | Reviver position at revive completion, cm |
| `victim_id` | Account ID of the player who was revived |
| `victim_x/y/z` | Victim position at revive completion, cm |
| `used_trauma_bag` | Boolean — Trauma Bag shortens the revive animation |

**Per-match averages:** ~25 revives / match (median 25). Overall revive rate ≈ **29%**
of DBNO episodes.

**⚠ Open issue:** `reviver_id` is not yet filtered to `player_type == "user"`. Bot
revivers exist and should be excluded when the dependent variable is a human prosocial
act. (Tracked in `docs/STATE.md`.)

---

### Parquet: `kills.parquet` — kill events

`data/processed/kills.parquet`

One row per `LogPlayerKillV2` event — i.e., one per player death.

| Column | Notes |
|---|---|
| `match_id` | |
| `dbno_id` | Join key to the knock that preceded this kill. `-1` = direct kill (no DBNO). |
| `timestamp` | When the player died |
| `killer_id` | Account ID of the player who dealt the lethal damage (or zone/fall) |
| `killer_team` | |
| `victim_id` | Account ID of the player who died |
| `victim_team` | |
| `victim_x/y/z` | Victim position at death, cm |
| `is_suicide` | Boolean — zone bleed-out, fall, or self-inflicted |
| `assist_account_ids` | JSON-encoded list of account IDs who assisted the kill |

**Two categories:**
- `dbno_id == -1` (~29/match): *direct kills* — player was last alive in squad, so no
  DBNO state was possible. By definition `n_alive_teammates == 0`. Exclude from
  bystander-effect analysis.
- `dbno_id != -1` (~67/match): player died while downed. Joins to a row in `knocks`.

**Per-match averages:** ~96 total deaths / match; ~4 survivors.

---

### Parquet: `game_state.parquet` — zone snapshots

`data/processed/game_state.parquet`

One row per `LogGameStatePeriodic` event (~every 10 seconds per match).
Tracks the shrinking safe zone over time.

| Column | Notes |
|---|---|
| `match_id` | |
| `timestamp` | ISO datetime |
| `elapsed_time` | Seconds since match start |
| `num_alive_players` | Total real + bot players still alive (match-wide) |
| `num_alive_teams` | Total teams still alive |
| `safety_zone_x/y` | Center of the current safe zone, cm |
| `safety_zone_radius` | Radius of the safe zone, cm |
| `poison_zone_radius` | Radius of the current poison gas (outer/shrinking) ring, cm |

**Usage:** interpolate to knock timestamp (take last row where `timestamp ≤ knock_ts`
for a given `match_id`) to get zone state at the moment of any event.

**Derived:** distance from a player to the safe zone edge =
`dist(player_xy, safety_zone_xy) - safety_zone_radius` (in cm; negative = inside zone).

**Per-match:** ~135 snapshots / match.

---

### Parquet: `positions/<match_id>.parquet` — player position stream

`data/processed/positions/<match_id>.parquet` (one file per match)

One row per `LogPlayerPosition` event. Fired approximately every 24 seconds per player
while they are alive. Used to approximate player locations at arbitrary timestamps by
interpolating the nearest snapshot.

| Column | Notes |
|---|---|
| `timestamp` | ISO datetime |
| `account_id` | |
| `team_id` | |
| `x/y/z` | Player position, cm |
| `health` | Current HP (0–100) |
| `is_dbno` | Boolean — player is currently downed |
| `is_in_blue_zone` | Boolean — player is outside the safe zone |
| `num_alive_players` | Match-wide alive count at this tick |

**Stored per-match** (not merged) because a single file would be ~1 GB. Load per match
inside any per-match processing loop.

**Position lag:** snapshots fire every ~24 s per player, not on demand. Teammate
distance estimates at a knock moment carry ±24 s of lag. Use threshold features
(`n_within_Xm`) rather than raw distances where precision matters.

**Per-match:** ~6,000 rows / match (varies with player count and match duration).

---

## Unparsed raw data

These files exist on disk and are the source of truth, but no parquet table has been
built from them yet.

### `data/raw/players_lifetime/<account_id>.json.gz` — lifetime career stats

Available for players in the `players` table with `status == "fetched"`. Phase 2
collection has not yet run, so this directory is currently empty or near-empty.

Once fetched and parsed, will provide per-player career aggregates:
- `rounds_played`, `wins`, `losses`
- `kills`, `assists`, `dbnos`, `revives`
- `damage_dealt`, `headshot_kills`
- `longest_kill`, `max_kill_streaks`
- `walk_distance`, `ride_distance`
- `time_survived`, `heals`, `boosts`

These enable individual-level controls: a player's career revive rate, skill level,
and experience — covariates relevant to any analysis of individual behaviour.

### Telemetry event types not yet parsed

The raw `.json.gz` files in `data/raw/telemetry/` contain all events. The parser
(`src/parser.py`) currently extracts 6 event types. The following are skipped and
would need to be added to the parser and reprocessed:

| Event type | Count/match | What it contains |
|---|---|---|
| `LogPlayerTakeDamage` | ~7,670 | Every damage instance: attacker + victim accountIds and locations, damage amount, weapon, damage type, attack ID. Critical for enemy-proximity and under-fire covariates. |
| `LogHeal` | ~6,454 | Who healed (accountId, location), which item used. Prosocial signal (using limited med kits vs. hoarding them). |
| `LogPlayerAttack` | ~5,908 | Shots fired: accountId, weapon, fire mode, location. Activity proxy; partially redundant with TakeDamage. |
| `LogItemPickup` / `LogItemDrop` | ~13,000 | Loot behavior, item transfers between players. |
| `LogParachuteLanding` | ~114 | Final landing location for each player. Needed for premade-squad proxy (intra-team landing spread). |
| `LogSpecialZoneInCharacters` | ~231 | Which players are inside named zones (city names). |
| `LogVehicleRide` / `LogVehicleLeave` | ~596 | Vehicle use — movement strategy, team coordination. |
| `LogWeaponFireCount` | ~490 | Aggregate fire counts per weapon per player. |
| `LogCarePackageSpawn` / `LogCarePackageLand` | ~92 | High-value loot events; can affect positioning. |

---

## Coverage numbers

Verified empirically across the 2,951 processed matches:

| Metric | Per match (mean) | Total |
|---|---|---|
| Real players | ~98 | ~289,000 player-match observations |
| Squads | ~25 | |
| Kills | ~96 | ~283,000 |
| DBNO knocks | ~94 | ~277,816 |
| Direct kills (no DBNO) | ~29 | ~86,000 |
| Usable DBNO episodes | ~91 | ~269,000 |
| Revives | ~25 | ~73,212 |
| Revive rate | — | **≈ 29%** |
| Positions pings | ~6,000 | ~17.7 million |
| Zone snapshots | ~135 | ~398,000 |

---

## Data quirks and gotchas

**`dbno_id == -1`:** Events where the raw telemetry `dBNOId` field is null or 0 are
stored as `-1`. This includes all direct kills (last-alive squad member) and a small
number of bot events. Filter `knocks["dbno_id"] != -1` before building any episode table.

**Bot contamination:** `roster.player_type == "user_ai"` are AI bots. They appear in
knocks, revives, kills, and positions. Always join through `roster` and filter on
`player_type == "user"` before computing team context. Bot revivers exist in
`revives.parquet` (open issue — not yet filtered).

**Position interpolation:** teammate proximity at knock time is always approximate (±24 s)
because `LogPlayerPosition` is a periodic sample, not event-triggered. Positions are
stored per-match, not merged.

**`participants` vs. telemetry identity:** `participants.player_id` == `roster.account_id`
(both are `"account.xxx"` strings). But `participants.participant_id` is a different
internal ID used only by the match API; do not use it to join to telemetry tables.

**Revive vs. Recall:** Some maps have a Recall terminal that resurrects fully-dead players.
This uses different telemetry events (not `LogPlayerRevive`) and is not parsed.
`revives.parquet` contains only DBNO revives.

**`participants.parquet` covers all match types:** The participant-parsing step runs
before the `matchType` filter, so `participants.parquet` includes rows from skipped
(non-official, non-squad) matches. Join through `matches.parquet` if you need only
the 2,951 processed squad matches.

**Telemetry URL expiry:** CDN URLs for telemetry expire after ~7 days. The raw `.json.gz`
files in `data/raw/telemetry/` are the permanent copy. Matches with expired URLs are
marked `skipped` with `error = "CDN 403 - URL expired"`.
