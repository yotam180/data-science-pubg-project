"""
One-off script: pull real data samples and write docs/reference/sample-data-report.md
Run from project root: python src/debug/sample_report.py
"""

import gzip
import json
import sqlite3
import textwrap
from pathlib import Path

import pandas as pd

from ..config import (
    POSITIONS_DIR as POSITIONS,
    PROCESSED_DIR as PROCESSED,
    RAW_DIR as RAW_TELEM,
    RAW_MATCHES_DIR as RAW_MATCHES,
    STATE_DB as DB_PATH,
)

ROOT     = Path(__file__).parent.parent.parent   # src/debug/ -> src/ -> project root
OUT_PATH = ROOT / "docs/reference/sample-data-report.md"

db = sqlite3.connect(DB_PATH)  # DB_PATH is a Path object; sqlite3 accepts it
db.row_factory = sqlite3.Row

lines = []
def h(text): lines.append(f"\n{text}")
def p(text=""): lines.append(text)
def code(text, lang=""):
    lines.append(f"```{lang}")
    lines.append(str(text).rstrip())
    lines.append("```")


# ── Pick a good sample match ─────────────────────────────────────────────────
sample = db.execute(
    "SELECT * FROM matches WHERE status='processed' "
    "AND num_real_players >= 20 "
    "ORDER BY num_real_players DESC LIMIT 1"
).fetchone()

MID = sample["match_id"]

h("# PUBG Sample Data Report")
p()
p(f"Sample match: `{MID}`")
p(f"Map: {sample['map_name']}  |  Mode: {sample['game_mode']}  |  "
  f"Duration: {sample['duration']}s  |  Real players: {sample['num_real_players']}")
p()

# ── 1. DB ROW ────────────────────────────────────────────────────────────────
h("## 1. Match metadata (from SQLite `matches` table)")
p()
p("One row per match. This is the source of truth for status tracking and all "
  "match-level metadata.")
p()
code(
    "\n".join(f"  {k:<25} {sample[k]}" for k in sample.keys()),
    ""
)

# ── 2. RAW TELEMETRY EVENTS ──────────────────────────────────────────────────
h("## 2. Raw telemetry events")
p()
p(f"Source: `data/raw/telemetry/{MID}.json.gz`")
p()

telem_path = RAW_TELEM / f"{MID}.json.gz"
with gzip.open(telem_path, "rt", encoding="utf-8") as f:
    events = json.load(f)

# Event counts
from collections import Counter
counts = Counter(e.get("_T") for e in events)
h("### 2a. Event type counts")
p()
lines.append("| Event type | Count |")
lines.append("|------------|-------|")
for etype, cnt in sorted(counts.items(), key=lambda x: -x[1]):
    lines.append(f"| `{etype}` | {cnt:,} |")

# Sample one of each key event type
KEY_TYPES = [
    "LogMatchStart",
    "LogPlayerPosition",
    "LogPlayerMakeGroggy",
    "LogPlayerRevive",
    "LogPlayerKillV2",
    "LogGameStatePeriodic",
    "LogItemPickup",
    "LogHeal",
    "LogParachuteLanding",
    "LogPhaseChange",
]

h("### 2b. Sample event — one example per key event type")
p()
p("These are actual raw JSON objects exactly as they come off the CDN.")

by_type = {}
for e in events:
    t = e.get("_T")
    if t not in by_type:
        by_type[t] = e

for etype in KEY_TYPES:
    if etype not in by_type:
        continue
    h(f"#### `{etype}`")
    p()
    code(json.dumps(by_type[etype], indent=2), "json")

# ── 3. PARSED TABLES ─────────────────────────────────────────────────────────
h("## 3. Parsed parquet tables")
p()
p("These come from `collect process`. The per-match positions file is written "
  "immediately; the aggregate tables (knocks, revives, etc.) are written at the "
  "end of a full process run.")

# Positions (per-match)
pos_path = POSITIONS / f"{MID}.parquet"
h("### 3a. `positions/{matchId}.parquet`")
p()
if pos_path.exists():
    pos = pd.read_parquet(pos_path)
    p(f"Shape: {pos.shape[0]:,} rows × {pos.shape[1]} columns")
    p()
    p("**Columns:**")
    p()
    for col, dtype in pos.dtypes.items():
        p(f"- `{col}` ({dtype})")
    p()
    p("**First 5 rows:**")
    p()
    code(pos.head().to_string(), "")
    p()
    p("**Sample row (full):**")
    p()
    code(json.dumps(pos.iloc[0].to_dict(), default=str, indent=2), "json")
else:
    p("*(file not yet written)*")

# Aggregate tables
for name in ("matches", "roster", "knocks", "revives", "kills", "game_state"):
    fpath = PROCESSED / f"{name}.parquet"
    h(f"### 3b. `{name}.parquet`")
    p()
    if not fpath.exists():
        p("*(not yet written — process still running)*")
        continue
    df = pd.read_parquet(fpath)
    p(f"Shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
    p()
    p("**Columns:**")
    p()
    for col, dtype in df.dtypes.items():
        p(f"- `{col}` ({dtype})")
    p()
    p("**First 5 rows:**")
    p()
    code(df.head().to_string(), "")
    p()
    # Show one full row for the sample match if possible
    if "match_id" in df.columns:
        subset = df[df.match_id == MID]
        if not subset.empty:
            p(f"**One row for the sample match ({len(subset)} total in this match):**")
            p()
            code(json.dumps(subset.iloc[0].to_dict(), default=str, indent=2), "json")

# ── 4. DB STATUS OVERVIEW ────────────────────────────────────────────────────
h("## 4. Collection queue state (from SQLite)")
p()
status_rows = db.execute(
    "SELECT status, COUNT(*) as cnt FROM matches GROUP BY status ORDER BY cnt DESC"
).fetchall()
total = sum(r["cnt"] for r in status_rows)
lines.append("| Status | Count | % |")
lines.append("|--------|-------|---|")
for r in status_rows:
    lines.append(f"| `{r['status']}` | {r['cnt']:,} | {r['cnt']/total*100:.1f}% |")
lines.append(f"| **TOTAL** | **{total:,}** | 100% |")

p()
samples_rows = db.execute(
    "SELECT date_window, match_ids_returned, new_ids_added, called_at "
    "FROM samples_calls ORDER BY called_at DESC LIMIT 20"
).fetchall()
h("### Samples call history (most recent first)")
p()
lines.append("| Date window | Returned | New | Called at |")
lines.append("|-------------|----------|-----|-----------|")
for r in samples_rows:
    lines.append(
        f"| {r['date_window']} | {r['match_ids_returned']:,} | "
        f"{r['new_ids_added']:,} | {r['called_at']} |"
    )

# ── Write file ────────────────────────────────────────────────────────────────
out = "\n".join(lines)
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out, encoding="utf-8")
print(f"Written to {OUT_PATH}  ({len(out):,} chars)")
