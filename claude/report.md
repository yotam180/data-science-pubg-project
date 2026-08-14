# PUBG Bystander Effect - Full Analysis Report

**Generated:** 2026-08-08 14:12
**Dataset:** 3,004 matches | 226,445 DBNO episodes | 160,343 unique victims
**Runtime:** 49s
**Script:** claude/full_analysis.py

---

## Executive Summary

Research goal: test whether the **bystander effect** (diffusion of responsibility)
operates in PUBG squad gameplay. When a player is knocked down (DBNO state),
does having more alive teammates on their team REDUCE the probability of being revived?

### Key Findings

- **H1 (Teammate availability):** Each additional alive human teammate -> +7.16pp revive probability. OR=1.452 [1.435-1.468], p=0.00e+00. STRONGLY SUPPORTED.
- **H3 (Bystander effect/nonlinearity):** Quadratic term negative and significant (beta=-0.03757, LR p=0.0004). CONSISTENT WITH bystander effect (diminishing returns per teammate). Binned ORs: n=2vs1: 1.567, n=3vs2: 1.453.
- **H2 (Situational danger):** Zone pressure p=0.0000; active firefight (teammate_knocked_recently) OR=0.523 p=0.0000. Both are significant danger predictors of lower revive rate.
- **Bot structure:** Bots are on separate all-bot squads — NEVER on the same team as human players. n_alive_bot_teammates is always 0. Bots also never revive human players. Phantom bystander analysis is structurally impossible with this dataset.
- **Clustering:** ICC = 0.034 (3.4%) — use cluster-robust inference.
- **Model performance:** Best CV AUC = 0.6754. Adding social features to baseline: +0.0429 AUC. Top feature by standardized coefficient: n_alive_human_teammates.
- **Proximity (supplemental):** Position features add 4.45pp AUC over teammate-count alone in stale episodes.

---

## 1. Dataset Overview


**Episodes (DBNO events, human victims only):** 226,445
**Matches:** 3,004 — Episodes/match: 75.4
**Unique victim players:** 160,343

### Outcome distribution

| Outcome | N | % |
|---------|---|---|
| 0 — Died (bled out or finished off) | 161,641 | 71.4% |
| 1 — Revived by human teammate | 64,804 | 28.6% |
| 2 — Revived by bot teammate | 0 | 0.0% |

**Bot revive investigation:** All 8,351 rows in `revives.parquet` with
`ai.*` reviver IDs have `ai.*` victim IDs. Bots only revive other bots —
human DBNO players are never revived by bots in this telemetry dataset.
The trichotomous outcome collapses to binary for all analysis.

### Map distribution
- Tiger_Main: 1,245 matches (41.4%)
- Baltic_Main: 837 matches (27.9%)
- Savage_Main: 340 matches (11.3%)
- Summerland_Main: 268 matches (8.9%)
- Neon_Main: 211 matches (7.0%)
- Desert_Main: 126 matches (4.2%)
- Kiki_Main: 20 matches (0.7%)
- Chimera_Main: 15 matches (0.5%)
- DihorOtok_Main: 11 matches (0.4%)


## 2. H1 - Teammate Availability


### Revive rate by number of alive human teammates

|   n_alive_human_tm |   N_episodes |   human_revive_% |   95CI_lo |   95CI_hi |   per_capita_% |
|-------------------:|-------------:|-----------------:|----------:|----------:|---------------:|
|                  0 |     8450.000 |           18.760 |    17.900 |    19.600 |        nan     |
|                  1 |    45087.000 |           19.240 |    18.900 |    19.600 |         19.240 |
|                  2 |    78552.000 |           27.180 |    26.900 |    27.500 |         13.590 |
|                  3 |    94356.000 |           35.170 |    34.900 |    35.500 |         11.720 |

*n=0: victim is last human alive on team. Revive at n=0 requires a bot reviver —*
*confirmed zero in this dataset.*

### Statistical tests

**Chi-square test of independence (n=0,1,2,3 x human_revived):**
chi-sq(3) = 4406.54, p = 0.00e+00

**Linear trend (OLS slope):**
slope = 7.164pp per additional alive human teammate, p = 0.00e+00

**Logistic regression OR:**
OR = 1.452 [95% CI: 1.435-1.468] per additional teammate

**H1 SUPPORTED:** Strongly significant positive association.



## 3. H3 - Bystander Effect Nonlinearity


The bystander effect predicts **diminishing per-capita revive contribution** as group size grows.

### Per-capita revive contribution by n_alive_human_teammates

|   n_alive_human_tm |   N_episodes |   human_revive_% |   per_capita_% |
|-------------------:|-------------:|-----------------:|---------------:|
|                  1 |    45087.000 |           19.240 |         19.240 |
|                  2 |    78552.000 |           27.180 |         13.590 |
|                  3 |    94356.000 |           35.170 |         11.720 |

**Spearman rho (n_teammates vs per_capita_%):** rho = -1.000, p = 0.0000
Negative rho: per-capita contribution decreases with group size (bystander effect direction).

### Likelihood ratio test: quadratic vs linear term

| Quadratic coef (beta) | -0.037570 |
|---|---|
| p for quadratic term | 0.0004 |
| LR statistic | 12.64 |
| LR p-value | 0.0004 |

**Quadratic term negative and significant**: marginal benefit of each additional teammate DIMINISHES. Consistent with bystander effect.

### Binned odds ratios (marginal returns per additional teammate)

| Comparison | OR | 95% CI |
|---|---|---|
| n=2 vs n=1 | 1.567 | [1.523-1.612] |
| n=3 vs n=2 | 1.453 | [1.424-1.484] |

Diminishing marginal OR (OR_23 < OR_12) is consistent with bystander effect.



## 4. H2 - Situational Danger


### Revive rate by attacker distance quartile

| dist_q     |         N |   revive_rate |   med_dist_m |
|:-----------|----------:|--------------:|-------------:|
| Q1 (close) | 56612.000 |         0.226 |        4.373 |
| Q2         | 56611.000 |         0.218 |       14.944 |
| Q3         | 56611.000 |         0.266 |       36.038 |
| Q4 (far)   | 56611.000 |         0.435 |      109.136 |

**Log(attacker_dist) logistic OR:** 1.360
(farther attacker = safer = higher revive rate)

### Revive rate by zone pressure (inside vs outside safe zone)

| In safe zone | N | Revive rate |
|---|---|---|
| Outside (danger) | 11,820.0 | 0.255 |
| Inside | 214,625.0 | 0.288 |

chi-sq(1) = 59.87, p = 0.0000

### Revive rate by game phase

| phase          |          N |   revive_rate |
|:---------------|-----------:|--------------:|
| late (r<200m)  |  18435.000 |         0.262 |
| mid (200-500m) |  32151.000 |         0.336 |
| early (r>500m) | 175859.000 |         0.280 |

### Revive rate by teammate_knocked_recently

|   teammate_knocked_recently |          N |   revive_rate |
|----------------------------:|-----------:|--------------:|
|                           0 | 153724.000 |         0.326 |
|                           1 |  72721.000 |         0.202 |

chi-sq(1) = 3729.49, p = 0.0000
OR (tkr=1 vs 0) = 0.523
Active firefight SUPPRESSES revive probability.

### Revive rate by damage type (top 8)

| damage_type                         |          N |   revive_rate |
|:------------------------------------|-----------:|--------------:|
| Damage_Gun                          | 205036.000 |         0.278 |
| Damage_Explosion_Grenade            |  10643.000 |         0.288 |
| Damage_VehicleHit                   |   3048.000 |         0.530 |
| Damage_Instant_Fall                 |   1317.000 |         0.570 |
| Damage_Explosion_PanzerFaustWarhead |   1252.000 |         0.298 |
| Damage_Punch                        |   1206.000 |         0.488 |
| Damage_Gun_Penetrate_BRDM           |   1081.000 |         0.458 |
| Damage_Molotov                      |    925.000 |         0.278 |



## 5. Bot Structure Analysis


**Structural finding:** Bots and humans are on SEPARATE teams in PUBG.
Bots form their own all-bot squads (team IDs like 200, 201...) rather than
being mixed into human squads.

This has two important consequences:
1. `n_alive_bot_teammates` is always **0** for human victims — bots are never on
   the victim's team, so they cannot be "bystanders" from the teammate perspective.
2. The phantom bystander analysis (H4 extension) is not feasible with this data.

| Bot data check | Value |
|---|---|
| Episodes with any alive bot teammate | 0 |
| Human-bot shared team IDs across all matches | 0 |
| Total bot teams | 16,160 |
| Total human teams | 69,685 |

**Bot revive check:** All 8,351 bot-reviver rows have bot victims.
Bots only revive other bots within their own team.

**Implication for analysis:** The bystander effect hypothesis must focus entirely
on `n_alive_human_teammates`. Bot entities are isolated from human team dynamics.
`n_alive_bot_teammates` is dropped from all models (constant = 0, would cause
singular matrix in logistic regression).



## 6. Multivariate Models


### 5-fold stratified CV AUC comparison

| Model              |   N_features |   CV_AUC |   AUC_SD |
|:-------------------|-------------:|---------:|---------:|
| Baseline           |        6.000 |    0.632 |    0.003 |
| Social-opportunity |        8.000 |    0.675 |    0.003 |
| Full (+quad n_tm)  |        9.000 |    0.675 |    0.003 |

AUC increment Baseline -> Social-opportunity: 0.0429
This increment reflects the marginal predictive value of social/group-size features
beyond pure danger metrics.

### Full model coefficients (n=226,445 episodes with zone data)

McFadden pseudo-R-sq = 0.0672

| Feature                   |   coef |    OR |     p |   OR_lo |   OR_hi | sig   |
|:--------------------------|-------:|------:|------:|--------:|--------:|:------|
| const                     | -2.516 | 0.081 | 0.000 |   0.074 |   0.088 | ***   |
| log_attacker_dist         |  0.284 | 1.328 | 0.000 |   1.317 |   1.339 | ***   |
| outside_zone              | -0.159 | 0.853 | 0.000 |   0.816 |   0.892 | ***   |
| safety_zone_radius_m      |  0.000 | 1.000 | 0.056 |   1.000 |   1.000 |       |
| elapsed_time_s            |  0.000 | 1.000 | 0.191 |   1.000 |   1.000 |       |
| num_alive_players         | -0.006 | 0.994 | 0.000 |   0.993 |   0.995 | ***   |
| teammate_knocked_recently | -0.091 | 0.913 | 0.000 |   0.885 |   0.942 | ***   |
| n_alive_human_teammates   |  0.448 | 1.566 | 0.000 |   1.484 |   1.652 | ***   |
| n_other_downed_teammates  | -0.693 | 0.500 | 0.000 |   0.485 |   0.515 | ***   |
| n_sq                      |  0.027 | 1.027 | 0.000 |   1.014 |   1.041 | ***   |

### Feature importance via standardized logistic coefficients

Higher |Std_coef| = larger contribution to predicted log-odds.
(Conservative proxy — doesn't capture nonlinearities or interactions.)

| Feature                   |   Std_coef |   Abs_importance |
|:--------------------------|-----------:|-----------------:|
| n_alive_human_teammates   |      0.387 |            0.387 |
| n_other_downed_teammates  |     -0.358 |            0.358 |
| log_attacker_dist         |      0.352 |            0.352 |
| num_alive_players         |     -0.164 |            0.164 |
| n_sq                      |      0.089 |            0.089 |
| teammate_knocked_recently |     -0.042 |            0.042 |
| outside_zone              |     -0.035 |            0.035 |
| safety_zone_radius_m      |      0.020 |            0.020 |
| elapsed_time_s            |      0.015 |            0.015 |



## 7. Match-Level Clustering (ICC)


**Average episodes per match:** 75.4
**Between-match variance:** 0.00976
**Within-match variance (avg):** 0.19827
**Estimated ICC:** 0.0343 (3.4%)

ICC = 0.034: 3.4% of variation in human_revived is attributable to
match-level factors (team composition, map, match difficulty, bot density).

**Non-trivial ICC**: standard logistic regression SEs will be anti-conservative (too narrow). Cluster-robust SEs or mixed-effects logistic with match_id random intercept is recommended.

**Note on CV:** The 5-fold CV above splits stratified by y-label (not by match),
so some matches contribute episodes to both train and validation folds.
This slightly inflates AUC estimates. A match-stratified split would be more conservative.



## 8. Proximity Analysis (Supplemental, Stale Episodes)


**Note:** Uses stale episode table (~1,962 matches, binary `revived`, no bot separation).
Position-derived features carry a known +-24s lag.

### Revive rate by nearest human teammate distance at knock time

| dist_q        |         N |   revive_rate |
|:--------------|----------:|--------------:|
| Q1 (nearest)  | 55697.000 |         0.375 |
| Q2            | 55696.000 |         0.334 |
| Q3            | 55696.000 |         0.282 |
| Q4 (furthest) | 55697.000 |         0.164 |

### Revive rate by n_teammates_within_100m

|   n_within_100m |         N |   revive_rate |
|----------------:|----------:|--------------:|
|               0 | 17421.000 |         0.091 |
|               1 | 37000.000 |         0.217 |
|               2 | 68467.000 |         0.290 |
|               3 | 99898.000 |         0.349 |

### AUC comparison

| Model | CV AUC | SD |
|---|---|---|
| n_alive_teammates + attacker_dist | 0.6574 | 0.0014 |
| + min_dist_to_victim_m + n_within_100m | 0.7020 | 0.0020 |

**AUC gain from proximity features:** 4.45pp

**min_dist_to_victim_m in multivariate model:**
OR = 0.9911, p = 0.0000
Closer = higher revive probability (OR < 1 = shorter distance -> more likely revived).



## 9. Subgroup Analyses


### Revive rate by map

| map_name        |         N |   revive_rate |   mean_n_human_tm |
|:----------------|----------:|--------------:|------------------:|
| Baltic_Main     | 63453.000 |         0.300 |             2.130 |
| Chimera_Main    |   283.000 |         0.304 |             2.180 |
| Desert_Main     |  8572.000 |         0.310 |             2.128 |
| DihorOtok_Main  |   471.000 |         0.261 |             2.136 |
| Kiki_Main       |  1622.000 |         0.290 |             2.081 |
| Neon_Main       | 15496.000 |         0.290 |             2.138 |
| Savage_Main     | 27097.000 |         0.257 |             2.109 |
| Summerland_Main | 11519.000 |         0.250 |             2.093 |
| Tiger_Main      | 97932.000 |         0.287 |             2.170 |

### Revive rate: game phase x n_alive_human_teammates

| phase   |     0 |     1 |     2 |     3 |
|:--------|------:|------:|------:|------:|
| late    | 0.182 | 0.196 | 0.281 | 0.371 |
| mid     | 0.212 | 0.256 | 0.344 | 0.448 |
| early   | 0.162 | 0.174 | 0.257 | 0.340 |

*If bystander effect is weaker late-game (small zone, high danger), danger*
*may override diffusion of responsibility in endgame scenarios.*

### Interaction: n_alive_human_teammates x teammate_knocked_recently

|   n_alive_human_teammates |     0 |     1 |
|--------------------------:|------:|------:|
|                         0 | 0.208 | 0.133 |
|                         1 | 0.208 | 0.149 |
|                         2 | 0.328 | 0.178 |
|                         3 | 0.395 | 0.254 |

*Rows = n_alive_human_teammates (0-3); Cols = tkr (0=quiet, 1=active firefight)*

### Bot presence x n_alive_human_teammates (revive rate)

|   n_alive_human_teammates |     0 |
|--------------------------:|------:|
|                         1 | 0.192 |
|                         2 | 0.272 |
|                         3 | 0.352 |

*Rows = n_alive_human_teammates (1-3); Cols = has_bots (0/1)*



## 10. Episode Duration (Secondary DV)


### Episode duration (seconds) by outcome

|   outcome |      count |   mean |   median |    std |
|----------:|-----------:|-------:|---------:|-------:|
|         0 | 161036.000 | 14.900 |    8.300 | 17.800 |
|         1 |  64804.000 | 30.100 |   25.800 | 16.000 |

Kruskal-Wallis H = 58839.35, p = 0.00e+00

### Median episode duration by (outcome, n_alive_human_teammates)

|   outcome |      0 |      1 |      2 |      3 |
|----------:|-------:|-------:|-------:|-------:|
|         0 |  8.200 |  7.200 |  8.600 |  9.000 |
|         1 | 23.700 | 24.000 | 25.800 | 26.400 |

**Interpretation:** Death episodes getting LONGER with more alive teammates would
suggest the downed player waited for help that never came — indirect bystander evidence.
Human-revive episodes getting SHORTER with more teammates suggests faster mobilization.



## 11. Individual Tendency Proxy


Using `participants.parquet`: each player's in-dataset revive tendency
(total_revives/matches_played, among players with >= 3 appearances).

**Caveat:** participants.revives includes the current match -> mild leakage.
Treat as exploratory until lifetime API stats arrive from EC2.

**Players with >= 3 matches:** 417
**Episodes with matched tendency:** 897

**Spearman rho (victim's revives_pm -> being revived):** rho = 0.1593, p = 0.0000

Positive correlation: cooperative players (who revive others) also get revived more — team culture selection effect or in-match reciprocity.



## 12. Data Quality Checks


### Missing values in episode table

|                    |   missing_N |   missing_% |
|:-------------------|------------:|------------:|
| revive_ts          |  161641.000 |      71.380 |
| reviver_id         |  161641.000 |      71.380 |
| kill_ts            |   65409.000 |      28.890 |
| resolve_ts         |     605.000 |       0.270 |
| episode_duration_s |     605.000 |       0.270 |

### Implausible value counts

| Check | Count |
|---|---|
| attacker_dist_m < 0 | 75 |
| episode_duration_s < 0 | 0 |
| episode_duration_s > 300s | 0 |
| dbno_ids with >1 revive event | 370 |

### Outcome totals

| Outcome | N | % |
|---|---|---|
| 0 death | 161,641 | 71.4% |
| 1 human_revived | 64,804 | 28.6% |
| Total | 226,445 | 100% |



## 13. Caveats and Limitations

1. **No position features in primary analysis.** min_dist_to_victim_m and n_within_Xm
   require per-match position parquets stored on EC2. Section 8 uses stale episodes
   (~1,962 matches) for proximity analysis with old binary DV and no bot separation.

2. **Position lag +-24s.** Proximity features reflect the last position ping before
   the knock. Players who died between their last ping and the knock appear "nearby"
   spuriously — biases proximity effects upward.

3. **num_alive_players / num_alive_teams include bots.** Game state counts all alive
   entities. Bot density varies by phase; this may confound phase analysis.

4. **No individual tendency covariate from career stats.** Lifetime API data
   (revives_per_match) is being parsed on EC2 now. Absence increases residual
   variance and may confound H1 via omitted-variable bias (cooperative players
   self-select into cooperative teams).

5. **Single region / time window.** Results may not generalise across regions,
   seasons, or game updates.

6. **Map imbalance.** Dataset is skewed toward one map. Minority-map analyses
   are underpowered.

7. **No premade vs random squad distinction.** Cannot separate until
   LogParachuteLanding spread is parsed.

8. **participants.revives leakage** in Section 11. Use career API data for clean inference.

9. **ICC estimate is approximate** (variance decomposition, not GLMM).

10. **Outcome is binary.** Bots do not revive human players. The trichotomous
    outcome design is unnecessary for this dataset; pure binary simplifies modeling.

11. **CV AUC may be slightly inflated.** Stratified CV splits by episode, not by match.
    Some matches contribute to both train and validation folds. Match-stratified
    CV would be more conservative.

## 14. Recommended Full Pipeline

1. **Primary DV:** Binary human_revived = (outcome == 1). Trichotomous is unnecessary.

2. **Feature blocks (hierarchical model comparison):**
   - Block 1 Baseline: log_attacker_dist, outside_zone, safety_zone_radius_m,
     elapsed_time_s, num_alive_players, teammate_knocked_recently
   - Block 2 Social: + n_alive_human_teammates, n_alive_bot_teammates,
     n_other_downed_teammates
   - Block 3 Full: + n_alive_human_teammates^2, min_dist_to_victim_m,
     n_within_100m (from EC2 episodes), revives_per_match (lifetime API)

3. **Model:** Mixed-effects logistic with match_id random intercept
   (ICC = 0.034 justifies this). Use statsmodels BinomialBayesMixedGLM
   or pymer4/R lme4.

4. **H3 test:** LRT comparing linear vs quadratic n_alive_human_teammates.
   Also fit categorical version (n=0,1,2,3) and inspect conditional means.

5. **Still waiting from EC2:**
   - episodes.parquet with position features (build_episodes.py on 7,497 matches)
   - lifetime_stats.parquet (revives_per_match career covariate)
   - player_match_history.parquet (for H4 co-play history features)

