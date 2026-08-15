"""
Parse player match history and build co-play enrichment features.

Each player JSON contains their recent match history. We use this to build:
  - Co-play adjacency: who has played with whom and how often
  - Recency: when was the last co-play
  - Squad history: matches where they were on the same team

Output: data/processed/player_coplay_history.parquet
  With columns: player_id, teammate_id, num_coplay_matches, last_coplay_ts,
               num_squad_matches, avg_kills, avg_revives, etc.

Then enrich episodes with:
  - victim_coplay_with_teammates: count of matches victim played with each teammate
  - victim_coplay_recency: days since victim last played with each teammate
  - victim_facing_attacker: count of matches victim faced attacker in
  - etc.

Usage:
    python -m src.processing.parse_player_history
"""

import json
import warnings
from collections import defaultdict
from datetime import datetime
from gzip import open as gzip_open
from pathlib import Path

import pandas as pd
import numpy as np

warnings.filterwarnings("ignore")


def parse_player_history():
    """Parse raw player match history files and build co-play features."""

    # Resolve data path
    data_dir = Path.cwd().parent / "data" / "processed"
    if not data_dir.exists():
        data_dir = Path("data") / "processed"

    raw_dir = data_dir.parent / "raw" / "players_matches"
    OUTPUT = data_dir / "player_coplay_history.parquet"

    print("\n" + "=" * 80)
    print("PARSING PLAYER MATCH HISTORY AND BUILDING CO-PLAY FEATURES")
    print("=" * 80)

    if not raw_dir.exists():
        print(f"\nERROR: {raw_dir} not found")
        return None

    # Load participants and matches for lookups
    print("\nLoading reference tables...")
    participants = pd.read_parquet(data_dir / "participants.parquet")
    matches = pd.read_parquet(data_dir / "matches.parquet")

    print(f"  Participants: {len(participants):,}")
    print(f"  Matches: {len(matches):,}")

    # Build maps for fast lookup
    # match_id -> list of player_ids in that match
    match_players = participants.groupby("match_id")["player_id"].apply(list).to_dict()

    # match_id -> match metadata
    match_meta = matches.set_index("match_id").to_dict("index")

    # For each match, group players by team
    match_teams = (
        participants.groupby(["match_id", "team_id"])["player_id"]
        .apply(list)
        .reset_index()
        .rename(columns={"player_id": "team_players"})
    )
    match_team_map = {}
    for _, row in match_teams.iterrows():
        if row["match_id"] not in match_team_map:
            match_team_map[row["match_id"]] = {}
        match_team_map[row["match_id"]][row["team_id"]] = row["team_players"]

    print(f"  Built co-play index for {len(match_team_map):,} matches")

    # Scan player history files
    print(f"\nScanning {raw_dir} for player match history...")
    player_files = sorted(raw_dir.glob("*.json.gz"))
    print(f"  Found {len(player_files):,} player files")

    # Data structures to build co-play graph
    coplay_records = []
    skipped = 0
    parsed = 0
    errors = 0

    # Process files
    for i, fpath in enumerate(player_files, 1):
        if i % 50000 == 0 or i == len(player_files):
            print(f"  [{i}/{len(player_files)}] parsed={parsed} skipped={skipped} errors={errors}")

        try:
            with gzip_open(fpath, "rt", encoding="utf-8") as f:
                data = json.load(f)

            player_id = data["data"]["id"]  # account.XXXX format

            # Extract match history from relationships
            match_list = (
                data.get("data", {})
                .get("relationships", {})
                .get("matches", {})
                .get("data", [])
            )

            if not match_list:
                skipped += 1
                continue

            # Extract match IDs from the player's history
            player_match_ids = [m["id"] for m in match_list if m.get("id")]

            if not player_match_ids:
                skipped += 1
                continue

            # For each match this player was in, find teammates and build co-play edges
            for match_id in player_match_ids:
                if match_id not in match_players:
                    # Match is not in our sample (e.g., outside time window)
                    continue

                # Get metadata
                match_info = match_meta.get(match_id, {})
                match_created_at = match_info.get("created_at")  # ISO string
                game_mode = match_info.get("game_mode", "unknown")

                # Try to parse timestamp
                try:
                    match_ts = pd.to_datetime(match_created_at) if match_created_at else None
                except:
                    match_ts = None

                # Get all teammates (players on the same team as this player)
                if match_id in match_team_map:
                    player_team = None
                    player_teammates = []

                    # Find which team this player was on
                    for team_id, team_players in match_team_map[match_id].items():
                        if player_id in team_players:
                            player_team = team_id
                            # Get all players on this team except this player
                            player_teammates = [p for p in team_players if p != player_id]
                            break

                    # Create co-play records for each teammate
                    for teammate_id in player_teammates:
                        # Get teammate stats from this match
                        teammate_stats = participants[
                            (participants["match_id"] == match_id)
                            & (participants["player_id"] == teammate_id)
                        ]

                        teammate_kills = (
                            teammate_stats["kills"].iloc[0]
                            if not teammate_stats.empty
                            else None
                        )
                        teammate_revives = (
                            teammate_stats["revives"].iloc[0]
                            if not teammate_stats.empty
                            else None
                        )
                        teammate_assists = (
                            teammate_stats["assists"].iloc[0]
                            if not teammate_stats.empty
                            else None
                        )
                        teammate_dbnos = (
                            teammate_stats["dbnos"].iloc[0]
                            if not teammate_stats.empty
                            else None
                        )
                        teammate_damage = (
                            teammate_stats["damage_dealt"].iloc[0]
                            if not teammate_stats.empty
                            else None
                        )

                        coplay_records.append({
                            "player_id": player_id,
                            "teammate_id": teammate_id,
                            "match_id": match_id,
                            "match_ts": match_ts,
                            "game_mode": game_mode,
                            "teammate_kills": teammate_kills,
                            "teammate_revives": teammate_revives,
                            "teammate_assists": teammate_assists,
                            "teammate_dbnos": teammate_dbnos,
                            "teammate_damage": teammate_damage,
                        })

            parsed += 1

        except Exception as exc:
            errors += 1
            if errors <= 10:
                print(f"    Error parsing {fpath.name}: {exc}")

    print(f"\nDone scanning. parsed={parsed} skipped={skipped} errors={errors}")

    if not coplay_records:
        print("No co-play records found!")
        return None

    # Build co-play summary table from records
    print(f"\nBuilding co-play summary from {len(coplay_records):,} records...")
    coplay_df = pd.DataFrame(coplay_records)

    # Aggregate by (player_id, teammate_id)
    coplay_summary = (
        coplay_df.groupby(["player_id", "teammate_id"])
        .agg({
            "match_id": "count",  # num_coplay_matches
            "match_ts": ["min", "max"],  # first and last match
            "game_mode": lambda x: (x == "squad").sum(),  # num_squad_mode_matches
            "teammate_kills": ["mean", "min", "max"],
            "teammate_revives": ["mean", "sum"],
            "teammate_assists": "mean",
            "teammate_dbnos": "mean",
            "teammate_damage": ["mean", "sum"],
        })
        .reset_index()
    )

    # Flatten multi-level columns
    coplay_summary.columns = [
        "_".join(col).strip("_") if col[1] else col[0]
        for col in coplay_summary.columns.values
    ]

    # Rename for clarity
    coplay_summary = coplay_summary.rename(columns={
        "match_id_count": "num_coplay_matches",
        "match_ts_min": "first_coplay_ts",
        "match_ts_max": "last_coplay_ts",
        "game_mode_squad": "num_squad_mode_matches",
        "teammate_kills_mean": "teammate_avg_kills",
        "teammate_kills_min": "teammate_min_kills",
        "teammate_kills_max": "teammate_max_kills",
        "teammate_revives_mean": "teammate_avg_revives",
        "teammate_revives_sum": "teammate_total_revives",
        "teammate_assists_mean": "teammate_avg_assists",
        "teammate_dbnos_mean": "teammate_avg_dbnos",
        "teammate_damage_mean": "teammate_avg_damage",
        "teammate_damage_sum": "teammate_total_damage",
    })

    # Compute recency (days since last co-play)
    now = pd.Timestamp.now(tz="UTC")
    coplay_summary["days_since_last_coplay"] = (
        (now - coplay_summary["last_coplay_ts"]).dt.total_seconds() / 86400
    ).astype(float)

    coplay_summary = coplay_summary.sort_values(
        ["player_id", "num_coplay_matches"], ascending=[True, False]
    )

    print(f"\nBuilt summary: {len(coplay_summary):,} unique (player, teammate) pairs")
    print(f"  Columns: {list(coplay_summary.columns)}")

    # Save
    coplay_summary.to_parquet(OUTPUT, index=False)
    print(f"\nSaved to: {OUTPUT}")
    print("=" * 80 + "\n")

    return coplay_summary


if __name__ == "__main__":
    parse_player_history()
