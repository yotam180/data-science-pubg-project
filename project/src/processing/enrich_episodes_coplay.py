"""
Enrich episodes table with co-play history features.

For each episode, compute:
  - Victim co-play with each teammate (recency, count, squad history)
  - Attacker co-play with each teammate
  - Victim vs attacker history (have they faced/played before)
  - Team composition co-play strength
  - Victim familiarity with attackers' squad
  - etc.

Modifies episodes.parquet in-place by adding new columns.

Usage:
    python -m src.processing.enrich_episodes_coplay
"""

import warnings
from pathlib import Path

import pandas as pd
import numpy as np

warnings.filterwarnings("ignore")


def enrich_episodes_coplay():
    """Enrich episodes with co-play history features."""

    DATA_DIR = Path.cwd().parent / "data" / "processed"
    if not (DATA_DIR / "episodes.parquet").exists():
        DATA_DIR = Path("data") / "processed"

    EPISODES_PATH = DATA_DIR / "episodes.parquet"
    COPLAY_PATH = DATA_DIR / "player_coplay_history.parquet"
    ROSTER_PATH = DATA_DIR / "roster.parquet"

    print("\n" + "=" * 80)
    print("ENRICHING EPISODES WITH CO-PLAY HISTORY")
    print("=" * 80)

    # Load data
    print("\nLoading tables...")
    ep = pd.read_parquet(EPISODES_PATH)
    coplay = pd.read_parquet(COPLAY_PATH)
    roster = pd.read_parquet(ROSTER_PATH)

    print(f"  Episodes: {len(ep):,} rows")
    print(f"  Co-play pairs: {len(coplay):,}")

    # Get human players for reference
    human_players = set(roster[roster["player_type"] == "user"]["account_id"])

    print(f"\nComputing co-play features for {len(ep):,} episodes...")

    # Initialize new columns with NaN
    ep["victim_coplay_teammates_count"] = np.nan
    ep["victim_coplay_teammates_avg_freq"] = np.nan
    ep["victim_coplay_teammates_recent_days"] = np.nan
    ep["victim_squad_coplay_ratio"] = np.nan
    ep["victim_coplay_with_most_played_teammate"] = np.nan

    ep["attacker_coplay_victim"] = np.nan
    ep["attacker_coplay_victim_squad_matches"] = np.nan
    ep["attacker_coplay_victim_days_ago"] = np.nan

    ep["victim_vs_attacker_history"] = np.nan  # times they faced each other
    ep["victim_vs_attacker_last_encounter_days"] = np.nan

    ep["victim_attacker_shared_enemy"] = np.nan  # shared opponent matches
    ep["team_coplay_cohesion"] = np.nan  # average co-play among victim's team
    ep["attacker_team_coplay_cohesion"] = np.nan

    # For each episode, look up co-play history
    for idx, row in ep.iterrows():
        if idx % 10000 == 0:
            print(f"  [{idx}/{len(ep)}] processed")

        victim_id = row["victim_id"]
        attacker_id = row["attacker_id"]
        victim_team = row["victim_team"]
        attacker_team = row["attacker_team"]
        match_id = row["match_id"]

        # ===== VICTIM CO-PLAY WITH TEAMMATES =====
        # Get all players on victim's team in this match
        victim_teammates = roster[
            (roster["match_id"] == match_id)
            & (roster["team_id"] == victim_team)
            & (roster["account_id"] != victim_id)
            & (roster["player_type"] == "user")
        ]["account_id"].tolist()

        if victim_teammates:
            # Look up co-play history: victim with each teammate
            vc = coplay[
                (coplay["player_id"] == victim_id)
                & (coplay["teammate_id"].isin(victim_teammates))
            ]

            if not vc.empty:
                ep.at[idx, "victim_coplay_teammates_count"] = len(vc)
                ep.at[idx, "victim_coplay_teammates_avg_freq"] = vc[
                    "num_coplay_matches"
                ].mean()
                ep.at[idx, "victim_coplay_teammates_recent_days"] = vc[
                    "days_since_last_coplay"
                ].min()
                ep.at[idx, "victim_squad_coplay_ratio"] = (
                    vc["num_squad_mode_matches"].sum() / vc["num_coplay_matches"].sum()
                )
                ep.at[idx, "victim_coplay_with_most_played_teammate"] = vc[
                    "num_coplay_matches"
                ].max()

        # ===== ATTACKER CO-PLAY WITH VICTIM =====
        ac = coplay[
            (coplay["player_id"] == attacker_id) & (coplay["teammate_id"] == victim_id)
        ]

        if not ac.empty:
            ep.at[idx, "attacker_coplay_victim"] = ac["num_coplay_matches"].iloc[0]
            ep.at[idx, "attacker_coplay_victim_squad_matches"] = ac[
                "num_squad_mode_matches"
            ].iloc[0]
            ep.at[idx, "attacker_coplay_victim_days_ago"] = ac[
                "days_since_last_coplay"
            ].iloc[0]

        # ===== ATTACKER-VICTIM HISTORY (mutual co-play) =====
        # Did they ever play together (either direction)?
        av = coplay[
            (coplay["player_id"] == attacker_id) & (coplay["teammate_id"] == victim_id)
        ]
        va = coplay[
            (coplay["player_id"] == victim_id) & (coplay["teammate_id"] == attacker_id)
        ]

        if not av.empty:
            ep.at[idx, "victim_vs_attacker_history"] = av["num_coplay_matches"].iloc[
                0
            ]
            ep.at[idx, "victim_vs_attacker_last_encounter_days"] = av[
                "days_since_last_coplay"
            ].iloc[0]
        elif not va.empty:
            ep.at[idx, "victim_vs_attacker_history"] = va["num_coplay_matches"].iloc[
                0
            ]
            ep.at[idx, "victim_vs_attacker_last_encounter_days"] = va[
                "days_since_last_coplay"
            ].iloc[0]

        # ===== VICTIM TEAM CO-PLAY COHESION =====
        # Average co-play frequency among all pairs on victim's team
        if len(victim_teammates) > 1:
            team_coplay = []
            for tm1_idx, tm1 in enumerate(victim_teammates):
                for tm2 in victim_teammates[tm1_idx + 1 :]:
                    pair_coplay = coplay[
                        (
                            (coplay["player_id"] == tm1)
                            & (coplay["teammate_id"] == tm2)
                        )
                        | (
                            (coplay["player_id"] == tm2)
                            & (coplay["teammate_id"] == tm1)
                        )
                    ]
                    if not pair_coplay.empty:
                        team_coplay.append(pair_coplay["num_coplay_matches"].iloc[0])

            if team_coplay:
                ep.at[idx, "team_coplay_cohesion"] = np.mean(team_coplay)

        # ===== ATTACKER TEAM CO-PLAY COHESION =====
        attacker_teammates = roster[
            (roster["match_id"] == match_id)
            & (roster["team_id"] == attacker_team)
            & (roster["account_id"] != attacker_id)
            & (roster["player_type"] == "user")
        ]["account_id"].tolist()

        if len(attacker_teammates) > 1:
            att_team_coplay = []
            for tm1_idx, tm1 in enumerate(attacker_teammates):
                for tm2 in attacker_teammates[tm1_idx + 1 :]:
                    pair_coplay = coplay[
                        (
                            (coplay["player_id"] == tm1)
                            & (coplay["teammate_id"] == tm2)
                        )
                        | (
                            (coplay["player_id"] == tm2)
                            & (coplay["teammate_id"] == tm1)
                        )
                    ]
                    if not pair_coplay.empty:
                        att_team_coplay.append(
                            pair_coplay["num_coplay_matches"].iloc[0]
                        )

            if att_team_coplay:
                ep.at[idx, "attacker_team_coplay_cohesion"] = np.mean(att_team_coplay)

    print(f"\nFeature coverage:")
    for col in ep.columns:
        if col.startswith(
            (
                "victim_coplay",
                "attacker_coplay",
                "victim_vs_attacker",
                "team_coplay",
                "attacker_team_coplay",
            )
        ):
            coverage = ep[col].notna().sum()
            pct = coverage / len(ep) * 100
            print(f"  {col}: {coverage:,} ({pct:.1f}%)")

    # Save back to same file
    ep.to_parquet(EPISODES_PATH, index=False)

    print(f"\nEnriched episodes saved to: {EPISODES_PATH}")
    print(f"New shape: {ep.shape[0]:,} rows × {ep.shape[1]} columns")
    new_coplay_cols = [
        c
        for c in ep.columns
        if c.startswith(
            (
                "victim_coplay",
                "attacker_coplay",
                "victim_vs_attacker",
                "team_coplay",
                "attacker_team_coplay",
            )
        )
    ]
    print(f"New co-play columns: {len(new_coplay_cols)}")
    print("=" * 80 + "\n")

    return ep


if __name__ == "__main__":
    enrich_episodes_coplay()
