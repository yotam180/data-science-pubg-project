"""
Parse raw PUBG API responses into per-table DataFrames.

parse_match_meta  — match endpoint JSON  → participant stats
parse_telemetry   — telemetry event list → positional / combat tables
"""

import json

import pandas as pd


def parse_match_meta(match_id: str, data: dict) -> pd.DataFrame:
    """
    Extract participant stats from a match endpoint JSON response.

    returns:
        DataFrame, one row per player
    """
    included = data.get("included", [])

    # Build roster lookup: participant_id -> {team_id, rank, won}
    roster_by_participant: dict = {}
    for item in included:
        if item["type"] != "roster":
            continue
        r_attrs = item.get("attributes", {})
        r_stats = r_attrs.get("stats", {})
        won = r_attrs.get("won") == "true"
        for p in item.get("relationships", {}).get("participants", {}).get("data", []):
            roster_by_participant[p["id"]] = {
                "team_id": r_stats.get("teamId"),
                "rank": r_stats.get("rank"),
                "won": won,
            }

    rows = []
    for item in included:
        if item["type"] != "participant":
            continue
        p_id = item["id"]
        stats = item.get("attributes", {}).get("stats", {})
        roster = roster_by_participant.get(p_id, {})
        rows.append(
            {
                "match_id": match_id,
                "participant_id": p_id,
                "player_id": stats.get("playerId"),
                "name": stats.get("name"),
                "team_id": roster.get("team_id"),
                "rank": roster.get("rank"),
                "won": roster.get("won"),
                "kill_place": stats.get("killPlace"),
                "win_place": stats.get("winPlace"),
                "kills": stats.get("kills"),
                "assists": stats.get("assists"),
                "dbnos": stats.get("DBNOs"),
                "revives": stats.get("revives"),
                "damage_dealt": stats.get("damageDealt"),
                "headshot_kills": stats.get("headshotKills"),
                "kill_streaks": stats.get("killStreaks"),
                "longest_kill": stats.get("longestKill"),
                "team_kills": stats.get("teamKills"),
                "road_kills": stats.get("roadKills"),
                "vehicle_destroys": stats.get("vehicleDestroys"),
                "time_survived": stats.get("timeSurvived"),
                "walk_distance": stats.get("walkDistance"),
                "ride_distance": stats.get("rideDistance"),
                "swim_distance": stats.get("swimDistance"),
                "heals": stats.get("heals"),
                "boosts": stats.get("boosts"),
                "weapons_acquired": stats.get("weaponsAcquired"),
                "death_type": stats.get("deathType"),
            }
        )

    return pd.DataFrame(rows)


def _loc(obj: dict):
    """Return (x, y, z) from a character dict or a bare location dict."""
    if not obj:
        return None, None, None
    loc = obj.get("location", obj)
    return loc.get("x"), loc.get("y"), loc.get("z")


def parse_telemetry(match_id: str, events: list) -> dict:
    """
    Route telemetry events into per-table row lists.

    Returns a dict with keys:
        roster, knocks, revives, kills, game_state, positions  — each a DataFrame
        num_real_players                                        — int
    """
    roster = []
    knocks = []
    revives = []
    kills = []
    game_state = []
    positions = []

    for e in events:
        t = e.get("_T")
        ts = e.get("_D")

        if t == "LogMatchStart":
            for entry in e.get("characters", []):
                c = entry["character"]
                x, y, z = _loc(c)
                roster.append(
                    {
                        "match_id": match_id,
                        "account_id": c["accountId"],
                        "name": c["name"],
                        "team_id": c["teamId"],
                        "player_type": c["type"],  # "user" or "user_ai"
                        "start_x": x,
                        "start_y": y,
                        "start_z": z,
                    }
                )

        elif t == "LogPlayerPosition":
            c = e["character"]
            x, y, z = _loc(c)
            positions.append(
                {
                    "timestamp": ts,
                    "account_id": c["accountId"],
                    "team_id": c["teamId"],
                    "x": x,
                    "y": y,
                    "z": z,
                    "health": c.get("health"),
                    "is_dbno": c.get("isDBNO", False),
                    "is_in_blue_zone": c.get("isInBlueZone", False),
                    "num_alive_players": e.get("numAlivePlayers"),
                }
            )

        elif t == "LogPlayerMakeGroggy":
            a = e.get("attacker") or {}
            v = e.get("victim") or {}
            ax, ay, az = _loc(a)
            vx, vy, vz = _loc(v)
            knocks.append(
                {
                    "match_id": match_id,
                    "dbno_id": e.get("dBNOId"),
                    "timestamp": ts,
                    "attacker_id": a.get("accountId"),
                    "attacker_team": a.get("teamId"),
                    "attacker_x": ax,
                    "attacker_y": ay,
                    "attacker_z": az,
                    "victim_id": v.get("accountId"),
                    "victim_team": v.get("teamId"),
                    "victim_x": vx,
                    "victim_y": vy,
                    "victim_z": vz,
                    "weapon": e.get("damageCauserName"),
                    "distance": e.get("distance"),
                    "damage_type": e.get("damageTypeCategory"),
                }
            )

        elif t == "LogPlayerRevive":
            rv = e.get("reviver") or {}
            vic = e.get("victim") or {}
            rx, ry, rz = _loc(rv)
            vx, vy, vz = _loc(vic)
            revives.append(
                {
                    "match_id": match_id,
                    "dbno_id": e.get("dBNOId"),
                    "timestamp": ts,
                    "reviver_id": rv.get("accountId"),
                    "reviver_team": rv.get("teamId"),
                    "reviver_x": rx,
                    "reviver_y": ry,
                    "reviver_z": rz,
                    "victim_id": vic.get("accountId"),
                    "victim_x": vx,
                    "victim_y": vy,
                    "victim_z": vz,
                    "used_trauma_bag": e.get("useTraumaBag", False),
                }
            )

        elif t == "LogPlayerKillV2":
            kl = e.get("killer") or {}
            vic = e.get("victim") or {}
            vx, vy, vz = _loc(vic)
            kills.append(
                {
                    "match_id": match_id,
                    "dbno_id": e.get("dBNOId"),
                    "timestamp": ts,
                    "killer_id": kl.get("accountId"),
                    "killer_team": kl.get("teamId"),
                    "victim_id": vic.get("accountId"),
                    "victim_team": vic.get("teamId"),
                    "victim_x": vx,
                    "victim_y": vy,
                    "victim_z": vz,
                    "is_suicide": e.get("isSuicide", False),
                    # stored as JSON string so the parquet column stays flat
                    "assist_account_ids": json.dumps(e.get("assists_AccountId", [])),
                }
            )

        elif t == "LogGameStatePeriodic":
            gs = e.get("gameState", {})
            sp = gs.get("safetyZonePosition", {})
            game_state.append(
                {
                    "match_id": match_id,
                    "timestamp": ts,
                    "elapsed_time": gs.get("elapsedTime"),
                    "num_alive_players": gs.get("numAlivePlayers"),
                    "num_alive_teams": gs.get("numAliveTeams"),
                    "safety_zone_x": sp.get("x"),
                    "safety_zone_y": sp.get("y"),
                    "safety_zone_radius": gs.get("safetyZoneRadius"),
                    "poison_zone_radius": gs.get("poisonGasWarningRadius"),
                }
            )

    num_real = sum(1 for r in roster if r["player_type"] == "user")

    return {
        "roster": pd.DataFrame(roster),
        "knocks": pd.DataFrame(knocks),
        "revives": pd.DataFrame(revives),
        "kills": pd.DataFrame(kills),
        "game_state": pd.DataFrame(game_state),
        "positions": pd.DataFrame(positions),
        "num_real_players": num_real,
    }
