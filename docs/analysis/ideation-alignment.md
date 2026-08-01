# Ideation Alignment — PUBG Revival Study

Maps the Undermind ideation document (July 26, 2026) against what has actually been
built, flagging divergences, problems we've already solved, and problems the ideation
does not mention.

---

## Where we are fully aligned

### Research aim and conceptual model

The three predictor classes — opportunity/feasibility, cost/danger,
responsibility/cohesion — are the exact structure we built `episodes.parquet` around.
Every column maps to one of those three classes.

### H1: Teammate availability

| Ideation feature | Status | Column in episodes.parquet |
|---|---|---|
| Number of living human teammates | ✅ built | `n_alive_human_teammates` |
| Number of living bot teammates | ✅ built | `n_alive_bot_teammates` (new) |
| Distance to nearest living human teammate | ✅ built | `min_dist_human_m` |
| Distance to nearest living bot teammate | ✅ built | `min_dist_bot_m` (new) |
| Human teammates within 50 m | ✅ built | `n_human_within_50m` (new) |
| Human teammates within 100 m | ✅ built | `n_human_within_100m` |
| Human teammates within 200 m | ✅ built | `n_human_within_200m` (new) |
| Bot teammates within 50/100/200 m | ✅ built | `n_bot_within_50/100/200m` (new) |
| Whether at least one human is very close | ✅ derivable | `n_human_within_50m > 0` |
| Median distance to living teammates | ❌ not built | would need positions loop extension |

### H2: Situational danger

| Ideation feature | Status | Column |
|---|---|---|
| Attacker–victim distance | ✅ built | `attacker_dist_m` |
| Victim/teammate outside safe zone | ✅ built | derivable from `dist_to_zone_edge_m > 0` |
| Distance from victim to safe-zone edge | ✅ built | `dist_to_zone_edge_m` |
| Elapsed match time | ✅ built | `elapsed_time_s` |
| Number of alive players | ✅ built | `num_alive_players` |
| Number of alive teams | ✅ built | `num_alive_teams` |
| DBNO bleed-out timer | ❌ not available | not in telemetry — ideation notes this too |
| Enemy density / n_enemies_nearby | ❌ not built | requires `LogPlayerTakeDamage` parsing |

### H3: Nonlinear teammate count

No feature engineering needed beyond what's already built. The nonlinearity tests
(squared term, bins, tree-model thresholds, interaction terms) are modeling decisions,
not data-preparation tasks. `n_alive_teammates` is ready as a continuous variable;
bins `{0, 1, 2, 3}` are just `pd.cut`.

The raw data already hints at a nonlinear pattern: revive rates are 19.9% at 0,
18.8% at 1, 27.2% at 2, 35.8% at 3. The 1-teammate rate being lower than 0-teammate
is not real (see "bot contamination" below), but the 1→2→3 gradient is the core
H3 signal to model.

### Outcome definition

The ideation specified a binary DV (revived by human vs. not). We upgraded this to a
**trichotomous outcome** that better captures the actual causal structure:

| Value | Meaning |
|---|---|
| 0 | Episode ended in death (bled out or killed while downed) |
| 1 | Revived by a human teammate |
| 2 | Revived by a bot teammate |

Rationale: bot revivals are not noise to discard — they represent a mechanical substitute
for human prosocial behavior. Bot presence near the downed player likely suppresses human
revival probability (diffusion with a non-human agent). Including outcome=2 lets us test
that hypothesis directly.

`dbno_id == -1` exclusion and `player_type == "user"` victim filter are applied correctly.

### Validation design

The ideation's requirement — split by `match_id`, not by row — is not implemented yet
(we haven't started the modeling notebook), but the `match_id` column is present in
`episodes.parquet` precisely for this purpose.

---

## Where we diverged from the ideation

### H4: Historical familiarity — not built

The ideation describes co-play history features:
- Number of prior matches the victim and each alive teammate appeared on the same team
- Whether they played together in the immediately preceding match
- Prior pair-specific revive counts

**None of these are built.** Building them requires:
1. A per-match roster history across all collected matches
2. A per-event timestamp to establish "before this knock" ordering
3. Care to avoid leakage (only use matches *before* the knock date)

The ideation acknowledges sparsity as a concern. After measuring it: we have ~710k
unique player accounts across ~5k matches (~100 players/match, ~25 squads/match). In
a game with tens of millions of players and a 2-week collection window, the chance of
the same 4 teammates appearing together more than once is very low. Most player pairs
will have 0 prior shared matches in the dataset. H4 features will be extremely sparse
and may add little signal for most episodes.

**Recommendation:** Build them anyway as binary flags (has_any_prior_history: yes/no)
rather than counts, and test whether even the binary flag improves the model. If not,
drop from the full model.

### Feature blocks for model comparison — not defined yet

The ideation proposes three explicit feature blocks:
1. Baseline (timing, zone, attacker distance)
2. Social-opportunity (+ teammate availability, proximity, dispersion)
3. Full (+ historical familiarity, nonlinear terms)

These aren't blocking — they're analysis-time column subsets of `episodes.parquet`.
They need to be defined when the modeling notebook is built.

---

## Critical bugs / gaps not mentioned in the ideation

### 1. Bot revivers and alive-bot counts — FIXED in build_episodes.py

`episodes.parquet` now uses a **trichotomous `outcome`** (0/1/2) instead of a binary
`revived` flag. The reviver's `player_type` is resolved by cross-referencing
`revives.reviver_id` against `roster[player_type == "user"]`.

`n_alive_human_teammates` and `n_alive_bot_teammates` are now separate columns.
Episodes where `n_alive_human_teammates == 0` are no longer excluded — they have a
valid outcome (bot revival or death) and directly test whether bots substitute for
human prosocial behavior.

**Also fixed:** the previous `n_dead_before` counter pulled from all kills (humans +
bots), which caused bot deaths on mixed teams to undercount alive human teammates. The
fix separates `human_deaths` and `bot_deaths` before counting.

The episode-level bot filter (drop episodes with any `user_ai` alive teammate) from the
original ideation is **not applied** by design. Instead, `n_alive_bot_teammates` is a
covariate that lets the model capture the substitution effect. Episodes with bots
present are the scientifically interesting cases.

### 3. Position interpolation lag is worse than the ideation acknowledges

The ideation notes "±24 s position lag" as a concern. The actual implication is more
severe: at a typical run speed of ~5.5 m/s, a player can move 132 m in 24 seconds.
For the 100 m threshold (`n_within_100m`), a teammate who was 80 m away at the last
ping could be 212 m away at the knock, or vice versa.

**Practical mitigation (already applied):** use threshold features (`n_within_100m`)
rather than raw distances. Raw `min_dist_to_victim_m` should be treated as
higher-variance than it appears.

**Additional concern:** players who just died have no position pings after their death
event. If a teammate died between the last position ping and the knock, they may appear
in position data as "alive and nearby" when they are actually dead. The `n_alive_teammates`
count (built from kill timestamps, not position pings) is authoritative for alive status;
`n_within_100m` uses positions only and does not cross-validate against alive status.

### 4. `participants.parquet` is not squad-filtered

The `participants.parquet` table (per-player end-of-match API stats: kills, revives,
wins, etc.) covers ALL match types, including non-official and non-squad matches that
were skipped by the pipeline filter. Always join through `matches.parquet` on `match_id`
before using participants for any feature or leakage check.

**Also:** `participants.revives` is an end-of-match aggregate — using it as a predictor
for events during the match is data leakage. It can be used only for player-level
tendency features (career revive rate from the lifetime stats files), not as a per-episode
predictor.

### 5. The lifetime player stats are collected but not parsed

710k player lifetime JSON files are on the EC2 instance (`/data/raw/players_lifetime/`).
These would give per-player career stats: `revives_per_match`, `rounds_played`, kills,
damage dealt, etc. — exactly the individual-tendency covariate the ideation mentions for
H4.

None of these have been parsed into a parquet table yet. A parser step is needed
(load each `.json.gz`, extract `gameModeStats.squad.*` fields, write one row per player).

Once built, `revives_per_match` is a player-level tendency feature that controls for
individual differences in prosocial behavior — important for isolating the social/situational
effects the study cares about.

### 6. The EC2 instance was OOM-killed due to too many API services

Someone added API key services up to key 17 (34 extra systemd services total). On the
2 GB instance this OOM-killed sshd within ~3 minutes of every boot, making the server
inaccessible. Fixed by mounting the root EBS volume on a helper instance and deleting
the extra unit files. Now back to 3 services (matches, players, telemetry). Not relevant
to the analysis but worth knowing if EC2 access is lost again.

---

## Things we built that the ideation does not specify

| What | Why it matters |
|---|---|
| `episode_duration_s` as a secondary DV | Duration of the DBNO episode is a richer outcome than binary revive; may show dose–response with teammate count |
| `n_other_downed_teammates` | Directly measures competing revive demands on the same team at the moment of the knock — a responsibility-diffusion feature the ideation describes qualitatively but doesn't name |
| `teammate_knocked_recently` (30 s window) | Proxy for "the team is under fire" without needing TakeDamage events |
| `safety_zone_radius_m` | Continuous game-phase proxy (large = early game, small = late game) — better than elapsed time alone because matches vary in length |
| `weapon` and `damage_type` | Context columns (not predictors) — useful for subgroup analysis, e.g. blue-zone knocks vs gun knocks |
| SQLite pipeline with resumable state | Lets collection run across days/restarts without re-fetching already-processed matches |
| `participants.parquet` | Per-player end-of-match API stats — not yet used as features but available for tendency covariates |
| 5,240 per-match position parquets | Stored separately rather than merged; required for position-based features |

---

## Prioritized next steps before modeling

1. **Re-download fresh flat parquets from EC2** — the current local copies are stale
   (1,962 rows) due to an accidental overwrite. EC2 `collect process` is running and
   will finish in ~1–2 hours; then pull the updated files (~7,400 matches).

2. **Rebuild `episodes.parquet`** on the full dataset using the updated
   `build_episodes.py`. Bot DV, bot counts, and all 50/100/200 m thresholds are now
   in the script.

3. **Parse player lifetime JSONs** — write a parser for the 710k lifetime files to get
   `revives_per_match` and `rounds_played` as individual-tendency covariates.

4. **Define feature blocks** and build the modeling notebook per the ideation's
   baseline → social-opportunity → full comparison design. The trichotomous `outcome`
   supports both binary (outcome == 1 vs rest) and multinomial modeling.
