# DBNO Episode Accounting

How knock, revive, and kill events relate to each other numerically, and why the naive
arithmetic does not give the expected death count. Worked out empirically across 2,951
matches.

---

## The naive calculation and why it breaks

Starting point: 100 players, ~4 survive → ~96 deaths per match expected.

Observed per-match averages:
- Knocks (`LogPlayerMakeGroggy`): **94**
- Revives (`LogPlayerRevive`): **25**
- Kills (`LogPlayerKillV2`): **96**

A natural but wrong calculation: `94 knocks − 25 revives = 69 deaths`. That would leave
31 players alive — far more than the 4 we expect.

Two things break the naive arithmetic:

---

## Reason 1: Revived players are not permanently saved

The 25 revives do not represent 25 players who survive to the end. A revived player gets
back up and keeps fighting, but they eventually die — either in a new DBNO episode or
directly. Their death is already counted somewhere in the 96 kills.

The correct framing: each knock episode ends in exactly one outcome, either a revive OR
a death. The episodes form a complete accounting:

```
92 unique DBNO episodes per match
  ├── 67 ended in death (victim bled out or was finished)
  └── 25 ended in revive (victim got back up — and later died via another episode)

+ 29 direct deaths per match (no DBNO episode at all)

= 96 total deaths  ✓
```

---

## Reason 2: ~29 players per match die without ever going DBNO

`LogPlayerMakeGroggy` is only fired when there is at least one alive teammate who could
potentially revive. When a player is the **last alive member of their squad**, the game
kills them directly — no crawling state, no revive window. Their death appears in
`LogPlayerKillV2` with `dBNOId = null` (stored as `-1` in our parquet tables after
parsing).

These 29 direct-kill deaths per match are **not a problem for the study**: by definition
they are cases where `n_alive_teammates = 0`, so no bystander effect is possible. They
naturally self-exclude because they never produce a `LogPlayerMakeGroggy` event.

---

## Verified numbers (2,951 matches)

```python
import pandas as pd
kills  = pd.read_parquet("data/processed/kills.parquet")
knocks = pd.read_parquet("data/processed/knocks.parquet")

n = kills["match_id"].nunique()
direct     = kills[kills["dbno_id"] == -1]    # dBNOId was null in raw telemetry
dbno_kills = kills[kills["dbno_id"] != -1]

print(len(direct)     / n)   # → 29.1  direct deaths per match
print(len(dbno_kills) / n)   # → 66.7  deaths from DBNO episodes
print(len(kills)      / n)   # → 95.8  total deaths per match  (≈ 96)
print(100 - len(kills)/n)    # → 4.2   survivors per match     ✓
```

Unique DBNO episode count (excluding `dbno_id = -1` noise):

```python
valid_knocks  = knocks[knocks["dbno_id"]  != -1]
valid_revives = revives[revives["dbno_id"] != -1]
valid_kills   = kills[kills["dbno_id"]    != -1]

# per match:
# unique knock episodes:  91.2
# unique revive episodes: 24.3
# unique kill episodes:   66.7
# identity: 24.3 + 66.7 = 91.0 ≈ 91.2  ✓
```

---

## Data quirk: dbno_id = -1

Events where the raw telemetry has no `dBNOId` field (or `dBNOId = 0`) are stored as
`-1` in our parquet tables by the parser's `e.get("dBNOId")` call. This includes:

- The 29 direct kills per match described above.
- A small number of bot-vs-bot events that slip through the `player_type` filter.

When building the episode feature table, filter `knocks["dbno_id"] != -1` first.

---

## Implication for dataset size

After excluding null `dbno_id` and direct-kill episodes:

| Quantity | Value |
|---|---|
| Usable DBNO episodes | ~269,000 across 2,951 matches |
| Episodes ending in death | ~197,000 (73%) |
| Episodes ending in revive | ~72,000 (27%) |
| Revive rate | **~27–29%** |

This is the population of bystander-effect events. Ample for statistical analysis.
