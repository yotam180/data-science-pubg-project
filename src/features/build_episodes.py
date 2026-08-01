"""
Build the DBNO episode feature table.

Output: data/processed/episodes.parquet
One row per usable DBNO knock episode (human victim, dbno_id != -1).

Features built:
  DV:         outcome (0=death, 1=human-revival, 2=bot-revival), episode_duration_s
  Human IVs:  n_alive_human_teammates
  Bot IVs:    n_alive_bot_teammates
  Exact:      attacker_dist_m, n_other_downed_teammates, teammate_knocked_recently,
              dist_to_zone_edge_m, safety_zone_radius_m, num_alive_players,
              num_alive_teams, elapsed_time_s
  Approx:     min_dist_human_m, n_human_within_50/100/200m  (±24s position lag)
              min_dist_bot_m,   n_bot_within_50/100/200m    (±24s position lag)
  Context:    map_name, weapon, damage_type
"""

import time
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path("data/processed")
POS_DIR = BASE / "positions"
OUT = BASE / "episodes.parquet"

t0 = time.time()

# ── 1. Load core tables ────────────────────────────────────────────────────────
print("Loading parquets...", flush=True)
matches = pd.read_parquet(BASE / "matches.parquet")[["match_id", "map_name"]]
knocks  = pd.read_parquet(BASE / "knocks.parquet")
revives = pd.read_parquet(BASE / "revives.parquet")
kills   = pd.read_parquet(BASE / "kills.parquet")
gs      = pd.read_parquet(BASE / "game_state.parquet")
roster  = pd.read_parquet(BASE / "roster.parquet")

# ── 2. Filter: real DBNO episodes only ────────────────────────────────────────
knocks = knocks[knocks["dbno_id"] != -1].copy()

roster_users = roster[roster["player_type"] == "user"][
    ["match_id", "account_id", "team_id"]
].copy()
roster_bots = roster[roster["player_type"] == "user_ai"][
    ["match_id", "account_id", "team_id"]
].copy()

real_ids = set(roster_users["account_id"])
bot_ids  = set(roster_bots["account_id"])

knocks = knocks[knocks["victim_id"].isin(real_ids)].copy()

print(f"  {len(knocks):,} usable knock episodes across {knocks['match_id'].nunique():,} matches")

# ── 3. DV: outcome (0=death, 1=human-revival, 2=bot-revival) ─────────────────
episodes = knocks.merge(
    revives[["match_id", "dbno_id", "timestamp", "reviver_id"]].rename(
        columns={"timestamp": "revive_ts"}
    ),
    on=["match_id", "dbno_id"],
    how="left",
)

revived_mask      = episodes["revive_ts"].notna()
human_revive_mask = revived_mask & episodes["reviver_id"].isin(real_ids)
bot_revive_mask   = revived_mask & ~episodes["reviver_id"].isin(real_ids)

episodes["outcome"] = 0
episodes.loc[human_revive_mask, "outcome"] = 1
episodes.loc[bot_revive_mask,   "outcome"] = 2

kill_ts = kills[["match_id", "dbno_id", "timestamp"]].rename(columns={"timestamp": "kill_ts"})
episodes = episodes.merge(kill_ts, on=["match_id", "dbno_id"], how="left")

episodes["knock_ts"]   = pd.to_datetime(episodes["timestamp"])
episodes["revive_ts"]  = pd.to_datetime(episodes["revive_ts"])
episodes["kill_ts"]    = pd.to_datetime(episodes["kill_ts"])
episodes["resolve_ts"] = episodes["revive_ts"].fillna(episodes["kill_ts"])
episodes["episode_duration_s"] = (
    (episodes["resolve_ts"] - episodes["knock_ts"]).dt.total_seconds()
)

# ── 4. n_alive_human_teammates, n_alive_bot_teammates ─────────────────────────
print("Computing alive teammate counts...", flush=True)

human_team_sizes = (
    roster_users.groupby(["match_id", "team_id"])
    .size()
    .reset_index(name="human_team_size")
)
bot_team_sizes = (
    roster_bots.groupby(["match_id", "team_id"])
    .size()
    .reset_index(name="bot_team_size")
)

# All deaths split by player type so bot deaths don't contaminate human counts
all_deaths = (
    kills[["match_id", "victim_id", "victim_team", "timestamp"]]
    .copy()
    .rename(columns={"victim_id": "dead_id", "victim_team": "dead_team", "timestamp": "death_ts"})
)
all_deaths["death_ts"] = pd.to_datetime(all_deaths["death_ts"])

human_deaths = all_deaths[all_deaths["dead_id"].isin(real_ids)].copy()
bot_deaths   = all_deaths[all_deaths["dead_id"].isin(bot_ids)].copy()

knock_slim = episodes[["match_id", "dbno_id", "victim_id", "victim_team", "knock_ts"]].copy()

# Human deaths before knock (excluding the victim themselves)
merged_hd = knock_slim.merge(
    human_deaths, left_on=["match_id", "victim_team"], right_on=["match_id", "dead_team"]
)
human_dead_before = (
    merged_hd[
        (merged_hd["death_ts"] < merged_hd["knock_ts"])
        & (merged_hd["dead_id"] != merged_hd["victim_id"])
    ]
    .groupby(["match_id", "dbno_id"])
    .size()
    .reset_index(name="n_human_dead_before")
)

# Bot deaths before knock (victim is always human, so no self-exclusion needed)
merged_bd = knock_slim.merge(
    bot_deaths, left_on=["match_id", "victim_team"], right_on=["match_id", "dead_team"]
)
bot_dead_before = (
    merged_bd[merged_bd["death_ts"] < merged_bd["knock_ts"]]
    .groupby(["match_id", "dbno_id"])
    .size()
    .reset_index(name="n_bot_dead_before")
)

episodes = episodes.merge(
    human_team_sizes, left_on=["match_id", "victim_team"], right_on=["match_id", "team_id"], how="left"
)
episodes = episodes.merge(
    bot_team_sizes.rename(columns={"team_id": "_bot_team_id"}),
    left_on=["match_id", "victim_team"], right_on=["match_id", "_bot_team_id"], how="left"
).drop(columns=["_bot_team_id"])

episodes = episodes.merge(human_dead_before, on=["match_id", "dbno_id"], how="left")
episodes = episodes.merge(bot_dead_before,   on=["match_id", "dbno_id"], how="left")

episodes["human_team_size"]     = episodes["human_team_size"].fillna(0).astype(int)
episodes["bot_team_size"]       = episodes["bot_team_size"].fillna(0).astype(int)
episodes["n_human_dead_before"] = episodes["n_human_dead_before"].fillna(0).astype(int)
episodes["n_bot_dead_before"]   = episodes["n_bot_dead_before"].fillna(0).astype(int)

# victim is human → subtract 1 from human count; all bots are teammates (no offset)
episodes["n_alive_human_teammates"] = (
    episodes["human_team_size"] - 1 - episodes["n_human_dead_before"]
).clip(lower=0)
episodes["n_alive_bot_teammates"] = (
    episodes["bot_team_size"] - episodes["n_bot_dead_before"]
).clip(lower=0)

# ── 5. n_other_downed_teammates ───────────────────────────────────────────────
print("Computing n_other_downed_teammates...", flush=True)

ep_slim = episodes[["match_id", "dbno_id", "victim_id", "victim_team", "knock_ts", "resolve_ts"]].copy()

merged_ep = knock_slim.merge(
    ep_slim.rename(columns={
        "dbno_id":     "other_dbno_id",
        "victim_id":   "other_victim_id",
        "victim_team": "other_victim_team",
        "knock_ts":    "other_knock_ts",
        "resolve_ts":  "other_resolve_ts",
    }),
    left_on=["match_id", "victim_team"],
    right_on=["match_id", "other_victim_team"],
)

currently_downed = merged_ep[
    (merged_ep["other_knock_ts"] < merged_ep["knock_ts"])
    & (merged_ep["other_dbno_id"] != merged_ep["dbno_id"])
    & (merged_ep["other_victim_id"] != merged_ep["victim_id"])
    & (
        merged_ep["other_resolve_ts"].isna()
        | (merged_ep["other_resolve_ts"] > merged_ep["knock_ts"])
    )
].groupby(["match_id", "dbno_id"]).size().reset_index(name="n_other_downed_teammates")

episodes = episodes.merge(currently_downed, on=["match_id", "dbno_id"], how="left")
episodes["n_other_downed_teammates"] = episodes["n_other_downed_teammates"].fillna(0).astype(int)

# ── 6. teammate_knocked_recently (30-second window before the knock) ───────────
print("Computing teammate_knocked_recently...", flush=True)

WINDOW = pd.Timedelta(seconds=30)

recent = merged_ep[
    (merged_ep["other_knock_ts"] >= (merged_ep["knock_ts"] - WINDOW))
    & (merged_ep["other_knock_ts"] < merged_ep["knock_ts"])
    & (merged_ep["other_dbno_id"] != merged_ep["dbno_id"])
].groupby(["match_id", "dbno_id"]).size().reset_index(name="_tmk")

episodes = episodes.merge(recent[["match_id", "dbno_id", "_tmk"]], on=["match_id", "dbno_id"], how="left")
episodes["teammate_knocked_recently"] = episodes["_tmk"].fillna(0) > 0
episodes = episodes.drop(columns=["_tmk"])

# ── 7. Zone features (game_state as-of join, per match) ───────────────────────
print("Computing zone features...", flush=True)

gs["gs_ts"] = pd.to_datetime(gs["timestamp"])
gs_sorted = gs.sort_values("gs_ts")

zone_chunks = []
for match_id, knock_group in episodes.groupby("match_id"):
    gs_m = gs_sorted[gs_sorted["match_id"] == match_id]
    if gs_m.empty:
        continue
    k = knock_group[["dbno_id", "knock_ts", "victim_x", "victim_y"]].sort_values("knock_ts")
    merged_z = pd.merge_asof(
        k,
        gs_m[["gs_ts", "num_alive_players", "num_alive_teams", "elapsed_time",
              "safety_zone_x", "safety_zone_y", "safety_zone_radius"]],
        left_on="knock_ts",
        right_on="gs_ts",
        direction="backward",
    )
    dist_center = np.sqrt(
        (merged_z["victim_x"] - merged_z["safety_zone_x"]) ** 2
        + (merged_z["victim_y"] - merged_z["safety_zone_y"]) ** 2
    ) / 100  # cm → m
    merged_z["dist_to_zone_edge_m"] = dist_center - merged_z["safety_zone_radius"] / 100
    merged_z["safety_zone_radius_m"] = merged_z["safety_zone_radius"] / 100
    merged_z["match_id"] = match_id
    zone_chunks.append(
        merged_z[["match_id", "dbno_id", "num_alive_players", "num_alive_teams",
                   "elapsed_time", "dist_to_zone_edge_m", "safety_zone_radius_m"]]
        .rename(columns={"elapsed_time": "elapsed_time_s"})
    )

zone_df = pd.concat(zone_chunks, ignore_index=True)
episodes = episodes.merge(zone_df, on=["match_id", "dbno_id"], how="left")

# ── 8. Attacker distance ──────────────────────────────────────────────────────
episodes["attacker_dist_m"] = episodes["distance"] / 100

# ── 9. Position-based features (human and bot teammates, 50/100/200 m) ────────
print("Computing position features (per-match loop)...", flush=True)


def _teammate_dists(k, teammate_ids, pos):
    """Return DataFrame[dbno_id, dist_m] — one row per (knock × teammate) pair."""
    parts = []
    for acc_id in teammate_ids:
        tm_pos = pos[pos["account_id"] == acc_id][["pos_ts", "x", "y"]]
        if tm_pos.empty:
            continue
        mp = pd.merge_asof(
            k.sort_values("knock_ts"),
            tm_pos,
            left_on="knock_ts",
            right_on="pos_ts",
            direction="backward",
        ).dropna(subset=["x", "y"])
        mp = mp[mp["victim_id"] != acc_id]
        if mp.empty:
            continue
        mp = mp.copy()
        mp["dist_m"] = (
            np.sqrt(
                (mp["x"] - mp["victim_x"]) ** 2 + (mp["y"] - mp["victim_y"]) ** 2
            )
            / 100
        )
        parts.append(mp[["dbno_id", "dist_m"]])
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["dbno_id", "dist_m"])


def _agg_dists(df, prefix):
    """Aggregate per-knock distances into min and within-threshold counts."""
    empty = pd.DataFrame(columns=[
        "dbno_id",
        f"min_dist_{prefix}_m",
        f"n_{prefix}_within_50m",
        f"n_{prefix}_within_100m",
        f"n_{prefix}_within_200m",
    ])
    if df.empty:
        return empty
    return (
        df.groupby("dbno_id")
        .agg(
            **{
                f"min_dist_{prefix}_m":    ("dist_m", "min"),
                f"n_{prefix}_within_50m":  ("dist_m", lambda x: (x <= 50).sum()),
                f"n_{prefix}_within_100m": ("dist_m", lambda x: (x <= 100).sum()),
                f"n_{prefix}_within_200m": ("dist_m", lambda x: (x <= 200).sum()),
            }
        )
        .reset_index()
    )


pos_chunks = []
match_ids = episodes["match_id"].unique()

for i, match_id in enumerate(match_ids):
    pos_path = POS_DIR / f"{match_id}.parquet"
    if not pos_path.exists():
        continue

    pos = pd.read_parquet(pos_path, columns=["timestamp", "account_id", "team_id", "x", "y"])
    pos["pos_ts"] = pd.to_datetime(pos["timestamp"])
    pos.sort_values("pos_ts", inplace=True)

    match_roster_humans = roster_users[roster_users["match_id"] == match_id]
    match_roster_bots   = roster_bots[roster_bots["match_id"] == match_id]
    knock_group = episodes[episodes["match_id"] == match_id].sort_values("knock_ts")

    human_parts = []
    bot_parts   = []

    for team_id, team_knocks in knock_group.groupby("victim_team"):
        k = team_knocks[["dbno_id", "knock_ts", "victim_id", "victim_x", "victim_y"]].copy()

        human_teammates = match_roster_humans[
            match_roster_humans["team_id"] == team_id
        ]["account_id"].tolist()
        bot_teammates = match_roster_bots[
            match_roster_bots["team_id"] == team_id
        ]["account_id"].tolist()

        h = _teammate_dists(k, human_teammates, pos)
        b = _teammate_dists(k, bot_teammates, pos)
        if not h.empty:
            human_parts.append(h)
        if not b.empty:
            bot_parts.append(b)

    human_all = pd.concat(human_parts, ignore_index=True) if human_parts else pd.DataFrame(columns=["dbno_id", "dist_m"])
    bot_all   = pd.concat(bot_parts,   ignore_index=True) if bot_parts   else pd.DataFrame(columns=["dbno_id", "dist_m"])

    match_agg = _agg_dists(human_all, "human").merge(
        _agg_dists(bot_all, "bot"), on="dbno_id", how="outer"
    )
    match_agg["match_id"] = match_id
    pos_chunks.append(match_agg)

    if (i + 1) % 250 == 0 or (i + 1) == len(match_ids):
        print(f"  {i+1}/{len(match_ids)} matches", flush=True)

pos_cols = [
    "min_dist_human_m", "n_human_within_50m", "n_human_within_100m", "n_human_within_200m",
    "min_dist_bot_m",   "n_bot_within_50m",   "n_bot_within_100m",   "n_bot_within_200m",
]
if pos_chunks:
    pos_df = pd.concat(pos_chunks, ignore_index=True)
    episodes = episodes.merge(pos_df, on=["match_id", "dbno_id"], how="left")
else:
    for col in pos_cols:
        episodes[col] = np.nan

# ── 10. Add map_name, tidy up ─────────────────────────────────────────────────
episodes = episodes.merge(matches, on="match_id", how="left")

keep = [
    "match_id", "dbno_id",
    # DVs
    "outcome", "episode_duration_s",
    # Key IVs
    "n_alive_human_teammates",
    "n_alive_bot_teammates",
    # Exact covariates
    "attacker_dist_m",
    "n_other_downed_teammates",
    "teammate_knocked_recently",
    "dist_to_zone_edge_m",
    "safety_zone_radius_m",
    "num_alive_players",
    "num_alive_teams",
    "elapsed_time_s",
    # Approx covariates (±24s position lag)
    "min_dist_human_m",
    "n_human_within_50m",
    "n_human_within_100m",
    "n_human_within_200m",
    "min_dist_bot_m",
    "n_bot_within_50m",
    "n_bot_within_100m",
    "n_bot_within_200m",
    # Context / filters
    "map_name",
    "weapon",
    "damage_type",
    "victim_id",
    "victim_team",
    "knock_ts",
]
episodes = episodes[[c for c in keep if c in episodes.columns]].copy()

episodes.to_parquet(OUT, index=False)

elapsed = time.time() - t0
print(f"\nDone in {elapsed:.0f}s -- {len(episodes):,} episodes -> {OUT}")
print(episodes.dtypes)
print(episodes[["outcome", "n_alive_human_teammates", "n_alive_bot_teammates",
                "episode_duration_s", "attacker_dist_m", "n_other_downed_teammates",
                "dist_to_zone_edge_m", "min_dist_human_m", "min_dist_bot_m"]].describe())
