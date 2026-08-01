import pyarrow.parquet as pq
import sqlite3
import os

db = sqlite3.connect("/home/ec2-user/pubg/data/state/collection.db")
BASE = "/home/ec2-user/pubg/data"


def filestems(directory, ext):
    result = set()
    for f in os.listdir(directory):
        name = f
        for e in reversed(ext.split(".")):
            if name.endswith("." + e):
                name = name[: -(len(e) + 1)]
        result.add(name)
    return result


print("Loading DB...", flush=True)

# 1. Match metadata files
need_meta = {
    r[0]
    for r in db.execute(
        "SELECT match_id FROM matches WHERE status NOT IN ('pending_meta','in_progress_meta','skipped')"
    )
}
have_meta = filestems(f"{BASE}/raw/matches", "json.gz")
missing_meta = sorted(need_meta - have_meta)

# 2. Telemetry files
need_telem = {
    r[0]
    for r in db.execute(
        "SELECT match_id FROM matches WHERE status IN ('telem_fetched','processed')"
    )
}
have_telem = filestems(f"{BASE}/raw/telemetry", "json.gz")
missing_telem = sorted(need_telem - have_telem)

# 3. Position parquets
processed_ids = {
    r[0] for r in db.execute("SELECT match_id FROM matches WHERE status='processed'")
}
have_positions = filestems(f"{BASE}/processed/positions", "parquet")
missing_positions = sorted(processed_ids - have_positions)

# 4. Player lifetime files
fetched_accts = {
    r[0] for r in db.execute("SELECT account_id FROM players WHERE status='fetched'")
}
not_found_accts = {
    r[0] for r in db.execute("SELECT account_id FROM players WHERE status='not_found'")
}
pending_accts_count = db.execute(
    "SELECT COUNT(*) FROM players WHERE status NOT IN ('fetched','not_found')"
).fetchone()[0]
have_player_files = filestems(f"{BASE}/raw/players_lifetime", "json.gz")
missing_player_files = sorted(fetched_accts - have_player_files)

print("DB loaded. Reading parquets...", flush=True)

# 5. Roster coverage
roster_path = f"{BASE}/processed/roster.parquet"
roster_cols, roster_rows, roster_match_count = [], 0, 0
processed_not_in_roster, roster_players_no_file = [], []
roster_total_players = 0
if os.path.exists(roster_path):
    rt = pq.read_table(roster_path)
    roster_cols = rt.schema.names
    roster_rows = len(rt)
    roster_match_ids = set(rt.column("match_id").to_pylist())
    roster_match_count = len(roster_match_ids)
    processed_not_in_roster = sorted(processed_ids - roster_match_ids)
    player_col = next(
        (
            c
            for c in rt.schema.names
            if "account" in c.lower() or "player_id" in c.lower()
        ),
        None,
    )
    if player_col:
        roster_player_ids = set(rt.column(player_col).to_pylist())
        roster_player_ids.discard(None)
        roster_total_players = len(roster_player_ids)
        roster_players_no_file = sorted(
            roster_player_ids - have_player_files - not_found_accts
        )

# 6. Parquet row counts
pq_counts = {}
for fname in ["knocks", "kills", "revives", "game_state", "matches", "roster"]:
    path = f"{BASE}/processed/{fname}.parquet"
    if os.path.exists(path):
        pq_counts[fname] = len(pq.read_table(path))

print("Done.", flush=True)

print(f"HAVE_META={len(have_meta)}")
print(f"NEED_META={len(need_meta)}")
print(f"MISSING_META_COUNT={len(missing_meta)}")
print(f"MISSING_META_SAMPLE={missing_meta[:5]}")
print(f"HAVE_TELEM={len(have_telem)}")
print(f"NEED_TELEM={len(need_telem)}")
print(f"MISSING_TELEM_COUNT={len(missing_telem)}")
print(f"MISSING_TELEM_SAMPLE={missing_telem[:5]}")
print(f"PROCESSED_IDS={len(processed_ids)}")
print(f"HAVE_POSITIONS={len(have_positions)}")
print(f"MISSING_POSITIONS_COUNT={len(missing_positions)}")
print(f"MISSING_POSITIONS_SAMPLE={missing_positions[:5]}")
print(f"FETCHED_PLAYERS={len(fetched_accts)}")
print(f"NOT_FOUND_PLAYERS={len(not_found_accts)}")
print(f"PENDING_PLAYERS={pending_accts_count}")
print(f"HAVE_PLAYER_FILES={len(have_player_files)}")
print(f"MISSING_PLAYER_FILES_COUNT={len(missing_player_files)}")
print(f"MISSING_PLAYER_FILES_SAMPLE={missing_player_files[:3]}")
print(f"ROSTER_COLS={roster_cols}")
print(f"ROSTER_ROWS={roster_rows}")
print(f"ROSTER_MATCH_COUNT={roster_match_count}")
print(f"PROCESSED_NOT_IN_ROSTER_COUNT={len(processed_not_in_roster)}")
print(f"PROCESSED_NOT_IN_ROSTER_SAMPLE={processed_not_in_roster[:5]}")
print(f"ROSTER_TOTAL_PLAYERS={roster_total_players}")
print(f"ROSTER_PLAYERS_NO_FILE_COUNT={len(roster_players_no_file)}")
print(f"ROSTER_PLAYERS_NO_FILE_SAMPLE={roster_players_no_file[:3]}")
print(f"PQ_COUNTS={pq_counts}")
