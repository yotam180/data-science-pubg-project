# Bystander Effect in PUBG — Research Guide

This document records what we know about the data available for studying the bystander effect
in PUBG squad matches, including event frequencies, extractable features, their sources, and
ready-to-run code snippets. Written so a future agent can pick this up and execute without
re-researching.

---

## 1. The core event chain

Every bystander-effect episode is anchored to a **DBNO** (Down But Not Out) event.

```
LogPlayerMakeGroggy  ──► LogPlayerRevive      (rescued — outcome = 1)
        │
        └──────────────► LogPlayerKillV2      (died — outcome = 0)
                         where victim.isDBNO = true
```

The `dBNOId` field links all three events together. It is present in all three event types
and is the join key for building episodes.

**Game mechanic note:** In squad mode, ALL alive teammates are automatically notified
via on-screen UI when a squadmate goes DBNO. So "noticing" can be assumed at 100% for
alive teammates — you do not need to model it. What varies is whether teammates act.

**Do not confuse with the Recall system:** Some PUBG maps have terminals where
*fully dead* teammates can be recalled. This is a different mechanic, uses different
events, and is NOT what we're studying. `LogPlayerRevive` only covers DBNO revives.

---

## 2. Event frequencies (measured across 2,951 processed matches)

```python
# How we measured this — run from project root:
import pandas as pd

knocks  = pd.read_parquet("data/processed/knocks.parquet")
revives = pd.read_parquet("data/processed/revives.parquet")
kills   = pd.read_parquet("data/processed/kills.parquet")

print(knocks.groupby("match_id").size().describe())
print(revives.groupby("match_id").size().describe())
```

| Metric | Value |
|---|---|
| Processed matches | 2,951 |
| Total DBNO episodes (knocks) | 277,816 |
| Total revives | 73,212 |
| **Revive rate** | **29%** |
| Knocks per match (mean) | 94.1 |
| Knocks per match (median) | 97 |
| Revives per match (mean) | 24.8 |
| Revives per match (median) | 25 |
| Knocks per match (min / max) | 39 / 143 |

**Takeaway:** DBNO events are very common — nearly 100 per match. The dataset yields
~280,000 episodes, far more than enough for statistical analysis. The 29% revive rate
provides meaningful outcome variance to model.

---

## 3. Parsed tables and their schemas

All tables live as flat parquet files in `data/processed/`. They are built by
`src/parser.py:parse_telemetry()` and written by the pipeline in `src/collect_cmds.py`.

### `knocks.parquet` — one row per DBNO event

| Column | Source field | Notes |
|---|---|---|
| `match_id` | injected | |
| `dbno_id` | `dBNOId` | Join key to revives and kills |
| `timestamp` | `_D` | ISO datetime string |
| `attacker_id` | `attacker.accountId` | The player who knocked |
| `attacker_team` | `attacker.teamId` | |
| `attacker_x/y/z` | `attacker.location` | Attacker position at moment of knock |
| `victim_id` | `victim.accountId` | The downed player |
| `victim_team` | `victim.teamId` | Use to look up teammates in roster |
| `victim_x/y/z` | `victim.location` | Victim position at moment of knock |
| `weapon` | `damageCauserName` | e.g. `WeapMP5K_C`, `WeapBerreta686_C` |
| `distance` | `distance` | Attacker–victim distance in cm at knock time |
| `damage_type` | `damageTypeCategory` | e.g. `Damage_Gun` |

### `revives.parquet` — one row per revive

| Column | Source field | Notes |
|---|---|---|
| `match_id` | injected | |
| `dbno_id` | `dBNOId` | Join key — matches knock that preceded this revive |
| `timestamp` | `_D` | |
| `reviver_id` | `reviver.accountId` | Which teammate performed the revive |
| `reviver_team` | `reviver.teamId` | |
| `reviver_x/y/z` | `reviver.location` | Reviver position at moment of revive |
| `victim_id` | `victim.accountId` | |
| `victim_x/y/z` | `victim.location` | Victim position at moment of revive |
| `used_trauma_bag` | `useTraumaBag` | Trauma bag = faster revive |

### `kills.parquet` — one row per death

| Column | Source field | Notes |
|---|---|---|
| `match_id` | injected | |
| `dbno_id` | `dBNOId` | Non-null; links to the knock that preceded death |
| `timestamp` | `_D` | |
| `killer_id` | `killer.accountId` | |
| `killer_team` | `killer.teamId` | |
| `victim_id` | `victim.accountId` | |
| `victim_team` | `victim.teamId` | |
| `victim_x/y/z` | `victim.location` | |
| `is_suicide` | `isSuicide` | |
| `assist_account_ids` | `assists_AccountId` | JSON-encoded list of assister IDs |

### `roster.parquet` — one row per player per match

Built from `LogMatchStart`. Use this to get all teammates for a given victim.

| Column | Notes |
|---|---|
| `match_id` | |
| `account_id` | |
| `name` | Display name |
| `team_id` | Key for grouping teammates |
| `player_type` | `"user"` or `"user_ai"` — filter to `"user"` only |
| `start_x/y/z` | Parachute spawn position |

### `positions.parquet` — timestamped position stream (stored per-match in subdirectory)

Built from `LogPlayerPosition`. One row per position ping (~every 24 seconds per player).

| Column | Notes |
|---|---|
| `timestamp` | |
| `account_id` | |
| `team_id` | |
| `x/y/z` | |
| `health` | |
| `is_dbno` | Whether this player is currently downed |
| `is_in_blue_zone` | |
| `num_alive_players` | Match-wide alive count at this tick |

**Important:** Positions are stored per-match in `data/processed/positions/<match_id>.parquet`,
NOT in a single merged file. Load them individually when processing a specific match.

### `game_state.parquet` — periodic zone snapshots

Built from `LogGameStatePeriodic`, every ~10 seconds.

| Column | Notes |
|---|---|
| `timestamp` | |
| `elapsed_time` | Seconds since match start |
| `num_alive_players` | |
| `num_alive_teams` | |
| `safety_zone_x/y` | Center of the current safe zone |
| `safety_zone_radius` | Radius in cm |
| `poison_zone_radius` | Radius of the shrinking poison gas |

---

## 4. Building DBNO episodes — the join

```python
import pandas as pd

knocks  = pd.read_parquet("data/processed/knocks.parquet")
revives = pd.read_parquet("data/processed/revives.parquet")
kills   = pd.read_parquet("data/processed/kills.parquet")

# Tag each knock with its outcome
episodes = knocks.merge(
    revives[["match_id", "dbno_id", "timestamp", "reviver_id",
             "reviver_x", "reviver_y", "reviver_z"]].rename(columns={"timestamp": "revive_ts"}),
    on=["match_id", "dbno_id"],
    how="left"
)
episodes["revived"] = episodes["reviver_id"].notna()

# Resolution timestamp: revive time if revived, kill time if not
kill_ts = kills[["match_id", "dbno_id", "timestamp"]].rename(columns={"timestamp": "kill_ts"})
episodes = episodes.merge(kill_ts, on=["match_id", "dbno_id"], how="left")
episodes["resolve_ts"] = episodes["revive_ts"].fillna(episodes["kill_ts"])

# Duration of the DBNO episode in seconds
episodes["knock_ts"] = pd.to_datetime(episodes["timestamp"])
episodes["resolve_ts"] = pd.to_datetime(episodes["resolve_ts"])
episodes["episode_duration_s"] = (
    episodes["resolve_ts"] - episodes["knock_ts"]
).dt.total_seconds()
```

---

## 5. Extractable features for each episode

### 5a. Features available directly from the knock event (no joins needed)

| Feature | How to compute | Column(s) |
|---|---|---|
| `attacker_dist_to_victim` | Direct field | `knocks.distance` (in cm, divide by 100 for metres) |
| `victim_in_blue_zone` | Need to join positions or check game_state — NOT in knocks directly | See §5c |
| `weapon` | Direct | `knocks.weapon` |
| `damage_type` | Direct | `knocks.damage_type` |
| `knock_timestamp` | Direct | `knocks.timestamp` |

### 5b. Team state at knock time (requires roster + kills)

How many teammates were alive when the victim was knocked?

```python
roster = pd.read_parquet("data/processed/roster.parquet")
roster_users = roster[roster["player_type"] == "user"]

# For each knock, find which teammates had already died before this timestamp
# kills.timestamp < knock.timestamp AND killer.victim_team == victim_team → dead teammate

def get_alive_teammates(knock_row, kills_df, roster_df):
    match_id  = knock_row["match_id"]
    victim_id = knock_row["victim_id"]
    team_id   = knock_row["victim_team"]
    ts        = knock_row["timestamp"]

    # All teammates (excluding victim)
    teammates = roster_df[
        (roster_df["match_id"] == match_id) &
        (roster_df["team_id"]  == team_id)  &
        (roster_df["account_id"] != victim_id)
    ]["account_id"].tolist()

    # Teammates who died before this knock
    dead_before = kills_df[
        (kills_df["match_id"]  == match_id) &
        (kills_df["victim_id"].isin(teammates)) &
        (kills_df["timestamp"] < ts)
    ]["victim_id"].tolist()

    alive = [t for t in teammates if t not in dead_before]
    return alive  # list of account_ids still alive

# Apply and derive count
episodes["alive_teammates"] = episodes.apply(
    lambda r: get_alive_teammates(r, kills, roster_users), axis=1
)
episodes["n_alive_teammates"] = episodes["alive_teammates"].apply(len)
# n_alive_teammates is the key bystander IV: values 0, 1, 2, or 3
```

### 5c. Teammate proximity at knock time (requires positions, approximate)

Positions are sampled ~every 24 seconds. The closest snapshot before the knock is used.

```python
def get_teammate_positions_at_knock(knock_row, positions_df, alive_teammates):
    """
    Returns list of (account_id, x, y, z) for each alive teammate,
    using their last known position before the knock timestamp.
    """
    ts      = knock_row["timestamp"]
    result  = []
    for tid in alive_teammates:
        snaps = positions_df[
            (positions_df["account_id"] == tid) &
            (positions_df["timestamp"]  <= ts)
        ].sort_values("timestamp")
        if snaps.empty:
            continue
        last = snaps.iloc[-1]
        result.append((tid, last["x"], last["y"], last["z"]))
    return result

import numpy as np

def dist_2d(x1, y1, x2, y2):
    return np.sqrt((x1 - x2)**2 + (y1 - y2)**2) / 100  # cm → metres

# For a given knock, compute distances from each alive teammate to the victim
def teammate_distances(knock_row, positions_df, alive_teammates):
    vx, vy = knock_row["victim_x"], knock_row["victim_y"]
    snapshots = get_teammate_positions_at_knock(knock_row, positions_df, alive_teammates)
    return [dist_2d(x, y, vx, vy) for _, x, y, _ in snapshots]

# Derived features per episode:
#   min_dist_to_victim   — distance of the closest alive teammate
#   avg_dist_to_victim   — average across all alive teammates
#   n_within_100m        — count of teammates within 100 m (threshold version, less sensitive to interpolation error)
```

### 5d. Concurrent DBNO teammates

Were other teammates also downed at the same moment? (Competing rescue demands.)

```python
def n_other_downed_at_knock(knock_row, knocks_df, kills_df, revives_df):
    """
    Count teammates who were in DBNO state at the time of this knock.
    A teammate is currently downed if:
      - They have a knock timestamp < this knock's timestamp
      - Their episode has not yet resolved (no revive or kill before this timestamp)
    """
    match_id  = knock_row["match_id"]
    team_id   = knock_row["victim_team"]
    ts        = knock_row["timestamp"]
    this_dbno = knock_row["dbno_id"]

    # Knocks on teammates before this timestamp
    prior = knocks_df[
        (knocks_df["match_id"]   == match_id) &
        (knocks_df["victim_team"] == team_id)  &
        (knocks_df["timestamp"]  <  ts)        &
        (knocks_df["dbno_id"]    != this_dbno)
    ]

    # Of those, how many are still unresolved (no revive or kill yet)?
    resolved_ids = set(
        revives_df[(revives_df["match_id"] == match_id) & (revives_df["timestamp"] < ts)]["dbno_id"]
    ) | set(
        kills_df[(kills_df["match_id"] == match_id) & (kills_df["timestamp"] < ts)]["dbno_id"]
    )
    return len([r for _, r in prior.iterrows() if r["dbno_id"] not in resolved_ids])
```

### 5e. Under-fire proxy

Were any alive teammates receiving damage around the time of the knock?

```python
# LogPlayerTakeDamage is NOT yet parsed into a parquet table.
# It exists in the raw telemetry JSON. To use it, you'd need to either:
#   (a) add it to src/parser.py and reprocess, or
#   (b) load raw telemetry per-match and extract inline.
#
# Proxy alternative using existing data:
# Check if a teammate appears as a victim in knocks within ±30s of this knock
# (i.e., a teammate was knocked in the same engagement window).

def teammate_knocked_recently(knock_row, knocks_df, alive_teammates, window_s=30):
    ts       = pd.to_datetime(knock_row["timestamp"])
    match_id = knock_row["match_id"]
    nearby = knocks_df[
        (knocks_df["match_id"]  == match_id) &
        (knocks_df["victim_id"].isin(alive_teammates)) &
        (pd.to_datetime(knocks_df["timestamp"]).between(ts - pd.Timedelta(seconds=window_s), ts))
    ]
    return len(nearby) > 0
```

### 5f. Zone pressure

```python
def zone_pressure(knock_row, game_state_df):
    """
    Distance from victim to the safe zone edge at time of knock.
    Negative = victim is inside safe zone. Positive = outside (in blue zone).
    """
    match_id = knock_row["match_id"]
    ts       = knock_row["timestamp"]
    vx, vy   = knock_row["victim_x"], knock_row["victim_y"]

    gs = game_state_df[
        (game_state_df["match_id"]  == match_id) &
        (game_state_df["timestamp"] <= ts)
    ].sort_values("timestamp")

    if gs.empty:
        return None
    last = gs.iloc[-1]

    dist_to_center = dist_2d(vx, vy, last["safety_zone_x"], last["safety_zone_y"])
    zone_radius_m  = last["safety_zone_radius"] / 100
    return dist_to_center - zone_radius_m  # metres from safe zone edge
```

### 5g. Game-state features (read directly from game_state_df at knock time)

```python
# Interpolate game_state to knock timestamp — same pattern as above (last row before ts)
# Gives you:
#   num_alive_players   — total alive in the match
#   num_alive_teams     — total alive teams
#   elapsed_time        — seconds since match start (early vs late game)
```

---

## 6. Feature summary table

| Feature | IV/covariate | Data quality | Source |
|---|---|---|---|
| `n_alive_teammates` | **Key IV** | Exact | roster + kills timestamps |
| `episode_duration_s` | DV (secondary) | Exact | revive_ts or kill_ts − knock_ts |
| `revived` | **DV (primary)** | Exact | knocks ⟕ revives join |
| `attacker_dist_to_victim` | Covariate | Exact | `knocks.distance` |
| `min_dist_alive_teammate_to_victim` | Covariate | ~Approximate (±24s position lag) | positions interpolation |
| `n_teammates_within_100m` | Covariate | ~Approximate | positions interpolation |
| `n_other_downed_teammates` | Covariate | Exact | knock episode tracking |
| `victim_in_blue_zone` | Covariate | Exact | `knocks` → join game_state |
| `dist_to_zone_edge_m` | Covariate | Exact | game_state zone radius |
| `num_alive_players_total` | Covariate | Exact | game_state or positions |
| `num_alive_teams` | Covariate | Exact | game_state |
| `elapsed_time_s` | Covariate | Exact | game_state |
| `teammate_knocked_recently` | Covariate (under-fire proxy) | Approximate | knocks ±30s window |
| `weapon` | Covariate | Exact | `knocks.weapon` |

**Not available without additional parsing:**
- `LogPlayerTakeDamage` → direct under-fire signal (add to parser.py to unlock)
- Line of sight (not in telemetry at all)
- Voice/text communication (not logged)
- Whether squad is premade vs. random (no direct flag)

---

## 7. Known data quirks

- **Position lag:** `LogPlayerPosition` fires ~every 24 seconds per player. Teammate
  distance estimates at the knock moment are interpolations from the nearest snapshot.
  Use threshold features (`n_within_Xm`) rather than raw distances where precision matters.

- **dBNOId join inflation:** When joining knocks → revives on `(match_id, dbno_id)`, the
  result may have slightly more rows than knocks alone. Investigate duplicate `dbno_id`
  values within a match if this matters.

- **All kills are post-DBNO:** In the processed data, 100% of `LogPlayerKillV2` events
  have a non-null `dbno_id`. This is correct for squad mode — every death goes through
  DBNO first (unless killed by blue zone, fall damage, etc., which may appear as kills
  with `dbno_id = 0` before the filter).

- **Positions stored per-match:** Unlike all other tables, positions are in
  `data/processed/positions/<match_id>.parquet`, not a single merged file. Load them
  per-match inside any per-match processing loop.

- **`player_type` filter:** Roster includes both `"user"` (real players) and `"user_ai"`
  (bots). Always filter to `player_type == "user"` when computing team context.
