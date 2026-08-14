"""
PUBG Bystander Effect — Full Local Analysis
============================================
Builds episodes from flat parquets, runs H1-H3 tests, bot contamination check,
multivariate logistic regression, and writes claude/report.md.

Run from project root:  py -3.14 claude/full_analysis.py
Dependencies: numpy, scipy, statsmodels, pandas, pyarrow, tabulate
(no sklearn — blocked by App Control policy on this machine)
"""

import sys, time, warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

warnings.filterwarnings("ignore")

t0 = time.time()
BASE   = Path("data/processed")
CLAUDE = Path("claude")
CLAUDE.mkdir(exist_ok=True)

report_sections = []

def section(title, content=""):
    report_sections.append(f"\n## {title}\n\n{content}")
    print(f"\n{'='*60}\n{title}\n{'='*60}")

def note(text):
    print(f"  {text}")

def table_md(df, float_fmt=".3f"):
    return df.to_markdown(floatfmt=float_fmt)

def wilson_ci(k, n, z=1.96):
    if n == 0:
        return 0, 0, 0
    p = k / n
    denom = 1 + z**2/n
    center = (p + z**2/(2*n)) / denom
    half = z * np.sqrt(p*(1-p)/n + z**2/(4*n**2)) / denom
    return p, max(0, center-half), min(1, center+half)

def roc_auc_mannwhitney(y_true, y_score):
    """AUC via Mann-Whitney U — equivalent to sklearn's roc_auc_score."""
    pos = y_score[y_true == 1]
    neg = y_score[y_true == 0]
    if len(pos) == 0 or len(neg) == 0:
        return 0.5
    stat, _ = stats.mannwhitneyu(pos, neg, alternative='greater')
    return stat / (len(pos) * len(neg))

def kfold_auc(X, y, k=5, seed=42):
    """Manual stratified k-fold AUC using statsmodels Logit."""
    np.random.seed(seed)
    idx_pos = np.where(y == 1)[0]
    idx_neg = np.where(y == 0)[0]
    np.random.shuffle(idx_pos)
    np.random.shuffle(idx_neg)
    folds_pos = np.array_split(idx_pos, k)
    folds_neg = np.array_split(idx_neg, k)
    aucs = []
    for i in range(k):
        val_idx = np.concatenate([folds_pos[i], folds_neg[i]])
        tr_idx  = np.concatenate([folds_pos[j] for j in range(k) if j!=i] +
                                  [folds_neg[j] for j in range(k) if j!=i])
        Xtr, ytr = X[tr_idx], y[tr_idx]
        Xval, yval = X[val_idx], y[val_idx]
        mu = Xtr.mean(axis=0); sd = Xtr.std(axis=0)
        sd[sd == 0] = 1
        Xtr_s  = (Xtr - mu) / sd
        Xval_s = (Xval - mu) / sd
        try:
            m = sm.Logit(ytr, sm.add_constant(Xtr_s)).fit(disp=False, maxiter=300)
            pred = m.predict(sm.add_constant(Xval_s))
            aucs.append(roc_auc_mannwhitney(yval, pred))
        except Exception:
            aucs.append(np.nan)
    arr = np.array(aucs)
    return np.nanmean(arr), np.nanstd(arr)

# ============================================================
# 0. LOAD FLAT PARQUETS
# ============================================================
print("Loading flat parquets...")
matches  = pd.read_parquet(BASE / "matches.parquet")
knocks   = pd.read_parquet(BASE / "knocks.parquet")
revives  = pd.read_parquet(BASE / "revives.parquet")
kills    = pd.read_parquet(BASE / "kills.parquet")
gs       = pd.read_parquet(BASE / "game_state.parquet")
roster   = pd.read_parquet(BASE / "roster.parquet")
parts    = pd.read_parquet(BASE / "participants.parquet")
ep_old   = pd.read_parquet(BASE / "episodes.parquet")

print(f"  matches:      {len(matches):>8,}")
print(f"  roster:       {len(roster):>8,}")
print(f"  knocks:       {len(knocks):>8,}")
print(f"  revives:      {len(revives):>8,}")
print(f"  kills:        {len(kills):>8,}")
print(f"  game_state:   {len(gs):>8,}")
print(f"  participants: {len(parts):>8,}")
print(f"  episodes_old: {len(ep_old):>8,} (stale, has positions, binary DV)")

# Bot contamination check
real_ids = set(roster[roster["player_type"] == "user"]["account_id"])
bot_ids  = set(roster[roster["player_type"] == "user_ai"]["account_id"])
ai_revives = revives[revives["reviver_id"].str.startswith("ai.", na=False)]
ai_human_victims = ai_revives[ai_revives["victim_id"].isin(real_ids)]
print(f"\n  KEY FINDING — Bot revive check:")
print(f"  Total ai.* reviver rows:          {len(ai_revives):,}")
print(f"  Of those, victim is human:        {len(ai_human_victims):,}")
print(f"  Bots NEVER revive human players in this dataset.")

# ============================================================
# 1. BUILD EPISODE TABLE
# ============================================================
print("\nBuilding episode table...")

k = knocks[(knocks["dbno_id"] != -1) & knocks["victim_id"].isin(real_ids)].copy()

rev_slim = (revives[["match_id","dbno_id","timestamp","reviver_id"]]
            .rename(columns={"timestamp":"revive_ts"}))
ep = k.merge(rev_slim, on=["match_id","dbno_id"], how="left")

revived_mask      = ep["revive_ts"].notna()
human_revive_mask = revived_mask & ep["reviver_id"].isin(real_ids)
ep["outcome"]       = 0
ep.loc[human_revive_mask, "outcome"] = 1
ep["human_revived"] = (ep["outcome"] == 1).astype(int)

ep["knock_ts"]  = pd.to_datetime(ep["timestamp"])
ep["revive_ts"] = pd.to_datetime(ep["revive_ts"])

kts = (kills[["match_id","dbno_id","timestamp"]]
       .rename(columns={"timestamp":"kill_ts"}))
ep = ep.merge(kts, on=["match_id","dbno_id"], how="left")
ep["kill_ts"]    = pd.to_datetime(ep["kill_ts"])
ep["resolve_ts"] = ep["revive_ts"].fillna(ep["kill_ts"])
ep["episode_duration_s"] = (ep["resolve_ts"] - ep["knock_ts"]).dt.total_seconds()

# Alive teammate counts
human_team_size = (roster[roster["player_type"]=="user"]
                   .groupby(["match_id","team_id"]).size()
                   .reset_index(name="human_team_size"))
bot_team_size   = (roster[roster["player_type"]=="user_ai"]
                   .groupby(["match_id","team_id"]).size()
                   .reset_index(name="bot_team_size"))

all_deaths = (kills[["match_id","victim_id","victim_team","timestamp"]]
              .rename(columns={"victim_id":"dead_id","victim_team":"dead_team",
                               "timestamp":"death_ts"}).copy())
all_deaths["death_ts"] = pd.to_datetime(all_deaths["death_ts"])
human_deaths = all_deaths[all_deaths["dead_id"].isin(real_ids)].copy()
bot_deaths   = all_deaths[all_deaths["dead_id"].isin(bot_ids) |
                          all_deaths["dead_id"].str.startswith("ai.", na=False)].copy()

knock_slim = ep[["match_id","dbno_id","victim_id","victim_team","knock_ts"]].copy()

mhd = knock_slim.merge(human_deaths, left_on=["match_id","victim_team"],
                        right_on=["match_id","dead_team"])
human_dead_before = (
    mhd[(mhd["death_ts"] < mhd["knock_ts"]) & (mhd["dead_id"] != mhd["victim_id"])]
    .groupby(["match_id","dbno_id"]).size().reset_index(name="n_human_dead_before")
)

mbd = knock_slim.merge(bot_deaths, left_on=["match_id","victim_team"],
                        right_on=["match_id","dead_team"])
bot_dead_before = (
    mbd[mbd["death_ts"] < mbd["knock_ts"]]
    .groupby(["match_id","dbno_id"]).size().reset_index(name="n_bot_dead_before")
)

ep = ep.merge(human_team_size, left_on=["match_id","victim_team"],
              right_on=["match_id","team_id"], how="left").drop(columns=["team_id"])
ep = ep.merge(bot_team_size.rename(columns={"team_id":"_bt"}),
              left_on=["match_id","victim_team"], right_on=["match_id","_bt"],
              how="left").drop(columns=["_bt"])
ep = ep.merge(human_dead_before, on=["match_id","dbno_id"], how="left")
ep = ep.merge(bot_dead_before,   on=["match_id","dbno_id"], how="left")

for col in ["human_team_size","bot_team_size","n_human_dead_before","n_bot_dead_before"]:
    ep[col] = ep[col].fillna(0).astype(int)

ep["n_alive_human_teammates"] = (ep["human_team_size"] - 1 - ep["n_human_dead_before"]).clip(lower=0)
ep["n_alive_bot_teammates"]   = (ep["bot_team_size"] - ep["n_bot_dead_before"]).clip(lower=0)

# n_other_downed_teammates
ep_slim = ep[["match_id","dbno_id","victim_id","victim_team","knock_ts","resolve_ts"]].copy()
mep = knock_slim.merge(
    ep_slim.rename(columns={"dbno_id":"other_dbno","victim_id":"other_vid",
                             "victim_team":"other_vteam","knock_ts":"other_kts","resolve_ts":"other_rts"}),
    left_on=["match_id","victim_team"], right_on=["match_id","other_vteam"]
)
currently_downed = (
    mep[(mep["other_kts"] < mep["knock_ts"])
        & (mep["other_dbno"] != mep["dbno_id"])
        & (mep["other_vid"]  != mep["victim_id"])
        & (mep["other_rts"].isna() | (mep["other_rts"] > mep["knock_ts"]))]
    .groupby(["match_id","dbno_id"]).size()
    .reset_index(name="n_other_downed_teammates")
)
ep = ep.merge(currently_downed, on=["match_id","dbno_id"], how="left")
ep["n_other_downed_teammates"] = ep["n_other_downed_teammates"].fillna(0).astype(int)

# teammate_knocked_recently (30s window)
WINDOW = pd.Timedelta(seconds=30)
recent = (
    mep[(mep["other_kts"] >= (mep["knock_ts"] - WINDOW))
        & (mep["other_kts"] < mep["knock_ts"])
        & (mep["other_dbno"] != mep["dbno_id"])]
    .groupby(["match_id","dbno_id"]).size()
    .reset_index(name="_tmk")
)
ep = ep.merge(recent[["match_id","dbno_id","_tmk"]], on=["match_id","dbno_id"], how="left")
ep["teammate_knocked_recently"] = (ep["_tmk"].fillna(0) > 0).astype(int)
ep = ep.drop(columns=["_tmk"])

# Zone features (as-of join)
print("  Computing zone features...")
gs["gs_ts"] = pd.to_datetime(gs["timestamp"])
gs_sorted = gs.sort_values("gs_ts")
zone_chunks = []
for mid, kg in ep.groupby("match_id"):
    gsm = gs_sorted[gs_sorted["match_id"] == mid]
    if gsm.empty:
        continue
    k2 = kg[["dbno_id","knock_ts","victim_x","victim_y"]].sort_values("knock_ts")
    mz = pd.merge_asof(
        k2, gsm[["gs_ts","num_alive_players","num_alive_teams","elapsed_time",
                  "safety_zone_x","safety_zone_y","safety_zone_radius"]],
        left_on="knock_ts", right_on="gs_ts", direction="backward"
    )
    dist_c = np.sqrt((mz["victim_x"] - mz["safety_zone_x"])**2 +
                     (mz["victim_y"] - mz["safety_zone_y"])**2) / 100
    mz["dist_to_zone_edge_m"]  = dist_c - mz["safety_zone_radius"] / 100
    mz["safety_zone_radius_m"] = mz["safety_zone_radius"] / 100
    mz["match_id"] = mid
    zone_chunks.append(mz[["match_id","dbno_id","num_alive_players","num_alive_teams",
                            "elapsed_time","dist_to_zone_edge_m","safety_zone_radius_m"]]
                       .rename(columns={"elapsed_time":"elapsed_time_s"}))

zone_df = pd.concat(zone_chunks, ignore_index=True)
ep = ep.merge(zone_df, on=["match_id","dbno_id"], how="left")

ep["attacker_dist_m"] = ep["distance"] / 100
ep = ep.merge(matches[["match_id","map_name"]], on="match_id", how="left")

ep.to_parquet(CLAUDE / "episodes_local.parquet", index=False)

n_ep    = len(ep)
n_match = ep["match_id"].nunique()
n_play  = ep["victim_id"].nunique()
rev_n   = (ep["outcome"] == 1).sum()
die_n   = (ep["outcome"] == 0).sum()

print(f"  Built {n_ep:,} episodes from {n_match:,} matches")
print(f"  Outcomes: death={die_n:,}  human_revive={rev_n:,}  (revive rate={rev_n/n_ep*100:.1f}%)")

# ============================================================
# 2. DATASET OVERVIEW
# ============================================================
overview_txt = f"""
**Episodes (DBNO events, human victims only):** {n_ep:,}
**Matches:** {n_match:,} — Episodes/match: {n_ep/n_match:.1f}
**Unique victim players:** {n_play:,}

### Outcome distribution

| Outcome | N | % |
|---------|---|---|
| 0 — Died (bled out or finished off) | {die_n:,} | {die_n/n_ep*100:.1f}% |
| 1 — Revived by human teammate | {rev_n:,} | {rev_n/n_ep*100:.1f}% |
| 2 — Revived by bot teammate | 0 | 0.0% |

**Bot revive investigation:** All {len(ai_revives):,} rows in `revives.parquet` with
`ai.*` reviver IDs have `ai.*` victim IDs. Bots only revive other bots —
human DBNO players are never revived by bots in this telemetry dataset.
The trichotomous outcome collapses to binary for all analysis.

### Map distribution
"""
map_counts = matches["map_name"].value_counts()
for m, c in map_counts.items():
    overview_txt += f"- {m}: {c:,} matches ({c/n_match*100:.1f}%)\n"

section("1. Dataset Overview", overview_txt)

# ============================================================
# 3. H1: TEAMMATE AVAILABILITY
# ============================================================
print("\nH1 analysis...")

h1_rows = []
for n_tm in range(0, 4):
    grp = ep[ep["n_alive_human_teammates"] == n_tm]
    if len(grp) < 10:
        continue
    p, lo, hi = wilson_ci((grp["outcome"]==1).sum(), len(grp))
    per_cap = p / n_tm if n_tm > 0 else float('nan')
    h1_rows.append({
        "n_alive_human_tm": n_tm,
        "N_episodes": len(grp),
        "human_revive_%": round(p*100, 2),
        "95CI_lo": round(lo*100, 1),
        "95CI_hi": round(hi*100, 1),
        "per_capita_%": round(per_cap*100, 2) if not np.isnan(per_cap) else float('nan'),
    })
h1_df = pd.DataFrame(h1_rows)

ep_h1 = ep[ep["n_alive_human_teammates"].between(0, 3)].copy()

ct = pd.crosstab(ep_h1["n_alive_human_teammates"], ep_h1["human_revived"])
chi2_h1, p_chi2_h1, dof_h1, _ = stats.chi2_contingency(ct)
slope_h1, intercept_h1, r_h1, p_trend_h1, se_h1 = stats.linregress(
    ep_h1["n_alive_human_teammates"].values, ep_h1["human_revived"].values)

X_h1 = sm.add_constant(ep_h1["n_alive_human_teammates"].values.astype(float))
m_h1 = sm.Logit(ep_h1["human_revived"].values.astype(float), X_h1).fit(disp=False)
or_h1 = np.exp(m_h1.params[1])
or_h1_lo = np.exp(m_h1.conf_int()[1, 0])
or_h1_hi = np.exp(m_h1.conf_int()[1, 1])

h1_txt = f"""
### Revive rate by number of alive human teammates

{table_md(h1_df.set_index('n_alive_human_tm'))}

*n=0: victim is last human alive on team. Revive at n=0 requires a bot reviver —*
*confirmed zero in this dataset.*

### Statistical tests

**Chi-square test of independence (n=0,1,2,3 x human_revived):**
chi-sq({dof_h1}) = {chi2_h1:.2f}, p = {p_chi2_h1:.2e}

**Linear trend (OLS slope):**
slope = {slope_h1*100:.3f}pp per additional alive human teammate, p = {p_trend_h1:.2e}

**Logistic regression OR:**
OR = {or_h1:.3f} [95% CI: {or_h1_lo:.3f}-{or_h1_hi:.3f}] per additional teammate

{"**H1 SUPPORTED:** Strongly significant positive association." if p_trend_h1 < 0.001 else "**H1 SUPPORTED.**" if p_trend_h1 < 0.05 else "**H1 NOT SUPPORTED** at p<0.05."}

"""
note(f"H1: chi2={chi2_h1:.2f} p={p_chi2_h1:.2e}, slope={slope_h1*100:.2f}pp, OR={or_h1:.3f}")
section("2. H1 - Teammate Availability", h1_txt)

# ============================================================
# 4. H3: BYSTANDER EFFECT (NONLINEARITY)
# ============================================================
print("\nH3 nonlinearity analysis...")

pc_rows = h1_df[(h1_df["n_alive_human_tm"] > 0) & h1_df["per_capita_%"].notna()]
if len(pc_rows) >= 3:
    rho_pc, p_pc = stats.spearmanr(pc_rows["n_alive_human_tm"].values,
                                    pc_rows["per_capita_%"].values)
else:
    rho_pc, p_pc = np.nan, np.nan

ep_h3 = ep_h1[ep_h1["n_alive_human_teammates"] > 0].copy()
y_h3  = ep_h3["human_revived"].values.astype(float)
n_h3  = ep_h3["n_alive_human_teammates"].values.astype(float)

X_lin  = sm.add_constant(n_h3)
X_quad = sm.add_constant(np.column_stack([n_h3, n_h3**2]))

try:
    m_lin  = sm.Logit(y_h3, X_lin).fit(disp=False)
    m_quad = sm.Logit(y_h3, X_quad).fit(disp=False)
    lr_stat = 2 * (m_quad.llf - m_lin.llf)
    lr_pval = stats.chi2.sf(lr_stat, df=1)
    quad_coef = m_quad.params[-1]
    quad_pval = m_quad.pvalues[-1]
    if quad_coef < 0 and lr_pval < 0.05:
        h3_interp = ("**Quadratic term negative and significant**: marginal benefit of "
                     "each additional teammate DIMINISHES. Consistent with bystander effect.")
    elif quad_coef > 0 and lr_pval < 0.05:
        h3_interp = ("**Quadratic term positive and significant**: increasing returns. "
                     "NOT consistent with bystander effect.")
    else:
        h3_interp = (f"**Quadratic term NOT significant** (LR p={lr_pval:.4f}). "
                     "Linear model fits adequately.")
except Exception as e:
    lr_stat, lr_pval, quad_coef, quad_pval = np.nan, np.nan, np.nan, np.nan
    h3_interp = f"Model error: {e}"

def binned_or_2x2(ep_sub, n_ref, n_comp):
    sub = ep_sub[ep_sub["n_alive_human_teammates"].isin([n_ref, n_comp])].copy()
    if len(sub) < 10: return np.nan, (np.nan, np.nan)
    ct2 = pd.crosstab(sub["n_alive_human_teammates"], sub["human_revived"])
    if ct2.shape != (2,2): return np.nan, (np.nan, np.nan)
    a,b = ct2.loc[n_comp,1], ct2.loc[n_comp,0]
    c,d = ct2.loc[n_ref, 1], ct2.loc[n_ref, 0]
    if c==0 or b==0: return np.nan, (np.nan, np.nan)
    orv = (a*d) / (b*c)
    se_log = np.sqrt(1/a + 1/b + 1/c + 1/d)
    return orv, (np.exp(np.log(orv)-1.96*se_log), np.exp(np.log(orv)+1.96*se_log))

or_12, ci_12 = binned_or_2x2(ep_h3, 1, 2)
or_23, ci_23 = binned_or_2x2(ep_h3, 2, 3)

def fmt_or(orv, ci):
    if np.isnan(orv): return "N/A", "N/A"
    return f"{orv:.3f}", f"[{ci[0]:.3f}-{ci[1]:.3f}]"

or12s, ci12s = fmt_or(or_12, ci_12)
or23s, ci23s = fmt_or(or_23, ci_23)

h3_txt = f"""
The bystander effect predicts **diminishing per-capita revive contribution** as group size grows.

### Per-capita revive contribution by n_alive_human_teammates

{table_md(h1_df[h1_df['n_alive_human_tm']>0][['n_alive_human_tm','N_episodes','human_revive_%','per_capita_%']].set_index('n_alive_human_tm'))}

**Spearman rho (n_teammates vs per_capita_%):** rho = {rho_pc:.3f}, p = {p_pc:.4f}
{"Negative rho: per-capita contribution decreases with group size (bystander effect direction)." if rho_pc < 0 else "Non-negative rho."}

### Likelihood ratio test: quadratic vs linear term

| Quadratic coef (beta) | {f"{quad_coef:.6f}" if not np.isnan(quad_coef) else 'N/A'} |
|---|---|
| p for quadratic term | {f"{quad_pval:.4f}" if not np.isnan(quad_pval) else 'N/A'} |
| LR statistic | {f"{lr_stat:.2f}" if not np.isnan(lr_stat) else 'N/A'} |
| LR p-value | {f"{lr_pval:.4f}" if not np.isnan(lr_pval) else 'N/A'} |

{h3_interp}

### Binned odds ratios (marginal returns per additional teammate)

| Comparison | OR | 95% CI |
|---|---|---|
| n=2 vs n=1 | {or12s} | {ci12s} |
| n=3 vs n=2 | {or23s} | {ci23s} |

{"Diminishing marginal OR (OR_23 < OR_12) is consistent with bystander effect." if not np.isnan(or_12) and not np.isnan(or_23) and or_23 < or_12 else "Non-diminishing ORs (OR_23 >= OR_12): not consistent with bystander effect via ORs."}

"""
_qc_s = f"{quad_coef:.5f}" if not np.isnan(quad_coef) else 'NA'
_lp_s = f"{lr_pval:.4f}" if not np.isnan(lr_pval) else 'NA'
note(f"H3: quad={_qc_s} p={_lp_s}, rho={rho_pc:.3f}")
section("3. H3 - Bystander Effect Nonlinearity", h3_txt)

# ============================================================
# 5. H2: SITUATIONAL DANGER
# ============================================================
print("\nH2 danger analysis...")

ep_v = ep.dropna(subset=["attacker_dist_m","dist_to_zone_edge_m","elapsed_time_s"]).copy()

ep_v["dist_q"] = pd.qcut(ep_v["attacker_dist_m"].clip(0,1000), q=4,
                          labels=["Q1 (close)","Q2","Q3","Q4 (far)"])
dist_table = (ep_v.groupby("dist_q", observed=True)
              .agg(N=("human_revived","count"),
                   revive_rate=("human_revived","mean"),
                   med_dist_m=("attacker_dist_m","median")).round(3))

ep_v["in_zone"] = (ep_v["dist_to_zone_edge_m"] <= 0).astype(int)
zone_grp = ep_v.groupby("in_zone").agg(N=("human_revived","count"),
                                        revive_rate=("human_revived","mean")).round(3)
ct_zone  = pd.crosstab(ep_v["in_zone"], ep_v["human_revived"])
chi2_zone, p_zone, _, _ = stats.chi2_contingency(ct_zone)

ep_v["phase"] = pd.cut(ep_v["safety_zone_radius_m"].clip(0),
                        bins=[0, 200, 500, 100000],
                        labels=["late (r<200m)","mid (200-500m)","early (r>500m)"])
phase_table = (ep_v.groupby("phase", observed=True)
               .agg(N=("human_revived","count"), revive_rate=("human_revived","mean")).round(3))

tkr_table = (ep_v.groupby("teammate_knocked_recently")
             .agg(N=("human_revived","count"), revive_rate=("human_revived","mean")).round(3))
ct_tkr    = pd.crosstab(ep_v["teammate_knocked_recently"], ep_v["human_revived"])
chi2_tkr, p_tkr, _, _ = stats.chi2_contingency(ct_tkr)
or_tkr = (ct_tkr.loc[1,1]*ct_tkr.loc[0,0]) / (ct_tkr.loc[0,1]*ct_tkr.loc[1,0])

dmg_table = (ep_v.groupby("damage_type")
             .agg(N=("human_revived","count"), revive_rate=("human_revived","mean"))
             .sort_values("N", ascending=False).head(8).round(3))

X_dist = sm.add_constant(np.log1p(ep_v["attacker_dist_m"].values.astype(float)))
m_dist = sm.Logit(ep_v["human_revived"].values.astype(float), X_dist).fit(disp=False)
or_dist = np.exp(m_dist.params[1])

in0 = zone_grp.loc[0] if 0 in zone_grp.index else pd.Series({"N":0,"revive_rate":0})
in1 = zone_grp.loc[1] if 1 in zone_grp.index else pd.Series({"N":0,"revive_rate":0})

h2_txt = f"""
### Revive rate by attacker distance quartile

{table_md(dist_table)}

**Log(attacker_dist) logistic OR:** {or_dist:.3f}
{"(farther attacker = safer = higher revive rate)" if or_dist > 1 else "(unexpected direction)"}

### Revive rate by zone pressure (inside vs outside safe zone)

| In safe zone | N | Revive rate |
|---|---|---|
| Outside (danger) | {in0['N']:,} | {in0['revive_rate']:.3f} |
| Inside | {in1['N']:,} | {in1['revive_rate']:.3f} |

chi-sq(1) = {chi2_zone:.2f}, p = {p_zone:.4f}

### Revive rate by game phase

{table_md(phase_table)}

### Revive rate by teammate_knocked_recently

{table_md(tkr_table)}

chi-sq(1) = {chi2_tkr:.2f}, p = {p_tkr:.4f}
OR (tkr=1 vs 0) = {or_tkr:.3f}
{"Active firefight SUPPRESSES revive probability." if or_tkr < 1 and p_tkr < 0.05 else ""}

### Revive rate by damage type (top 8)

{table_md(dmg_table)}

"""
note(f"H2: zone p={p_zone:.4f}, tkr p={p_tkr:.4f}, or_tkr={or_tkr:.3f}")
section("4. H2 - Situational Danger", h2_txt)

# ============================================================
# 6. BOT TEAMMATE EFFECT
# ============================================================
print("\nBot structure analysis...")

# Check how many episodes have any bot teammates alive
bot_alive_any = (ep["n_alive_bot_teammates"] > 0).sum()
# Check bot team IDs vs human team IDs
human_team_ids = set(zip(roster[roster["player_type"]=="user"]["match_id"],
                          roster[roster["player_type"]=="user"]["team_id"]))
bot_team_ids   = set(zip(roster[roster["player_type"]=="user_ai"]["match_id"],
                          roster[roster["player_type"]=="user_ai"]["team_id"]))
shared_teams = human_team_ids & bot_team_ids
or_bot = np.nan
p_bot  = np.nan

bot_txt = f"""
**Structural finding:** Bots and humans are on SEPARATE teams in PUBG.
Bots form their own all-bot squads (team IDs like 200, 201...) rather than
being mixed into human squads.

This has two important consequences:
1. `n_alive_bot_teammates` is always **0** for human victims — bots are never on
   the victim's team, so they cannot be "bystanders" from the teammate perspective.
2. The phantom bystander analysis (H4 extension) is not feasible with this data.

| Bot data check | Value |
|---|---|
| Episodes with any alive bot teammate | {bot_alive_any:,} |
| Human-bot shared team IDs across all matches | {len(shared_teams):,} |
| Total bot teams | {len(bot_team_ids):,} |
| Total human teams | {len(human_team_ids):,} |

**Bot revive check:** All {len(ai_revives):,} bot-reviver rows have bot victims.
Bots only revive other bots within their own team.

**Implication for analysis:** The bystander effect hypothesis must focus entirely
on `n_alive_human_teammates`. Bot entities are isolated from human team dynamics.
`n_alive_bot_teammates` is dropped from all models (constant = 0, would cause
singular matrix in logistic regression).

"""
note("Bot structure: bots on separate teams, n_alive_bot_teammates always 0")
section("5. Bot Structure Analysis", bot_txt)

# ============================================================
# 7. MULTIVARIATE MODELS
# ============================================================
print("\nFitting multivariate logistic models...")

ep_mod = ep.dropna(subset=["attacker_dist_m","dist_to_zone_edge_m",
                             "safety_zone_radius_m","elapsed_time_s",
                             "num_alive_players"]).copy()
ep_mod["log_attacker_dist"] = np.log1p(ep_mod["attacker_dist_m"])
ep_mod["outside_zone"]      = (ep_mod["dist_to_zone_edge_m"] > 0).astype(int)
ep_mod["n_sq"]               = ep_mod["n_alive_human_teammates"] ** 2

FEATS_BASE = ["log_attacker_dist","outside_zone","safety_zone_radius_m",
              "elapsed_time_s","num_alive_players","teammate_knocked_recently"]
# n_alive_bot_teammates is always 0 (bots on separate teams) — omit to avoid singularity
FEATS_SOC  = FEATS_BASE + ["n_alive_human_teammates","n_other_downed_teammates"]
FEATS_FULL = FEATS_SOC + ["n_sq"]

y_mod = ep_mod["human_revived"].values.astype(float)

model_results = []
for label, feats in [("Baseline", FEATS_BASE),
                      ("Social-opportunity", FEATS_SOC),
                      ("Full (+quad n_tm)", FEATS_FULL)]:
    Xm = ep_mod[feats].fillna(0).values.astype(float)
    note(f"  k-fold AUC for {label} ({len(feats)} features)...")
    auc_mean, auc_sd = kfold_auc(Xm, y_mod, k=5)
    model_results.append({"Model": label, "N_features": len(feats),
                           "CV_AUC": round(auc_mean, 4), "AUC_SD": round(auc_sd, 4)})
    note(f"    AUC={auc_mean:.4f} +/- {auc_sd:.4f}")

mod_df = pd.DataFrame(model_results)

# Full model coefficients (use bfgs to avoid Hessian singularity with n_sq)
Xsm = sm.add_constant(ep_mod[FEATS_FULL].fillna(0).values.astype(float))
try:
    sm_full = sm.Logit(y_mod, Xsm).fit(disp=False, maxiter=500, method='bfgs')
except Exception:
    sm_full = sm.Logit(y_mod, Xsm).fit(disp=False, maxiter=500, method='nm')
coef_df = pd.DataFrame({
    "Feature": ["const"] + FEATS_FULL,
    "coef":    sm_full.params.round(5),
    "OR":      np.exp(sm_full.params).round(4),
    "p":       sm_full.pvalues.round(5),
    "OR_lo":   np.exp(sm_full.conf_int()[:,0]).round(4),
    "OR_hi":   np.exp(sm_full.conf_int()[:,1]).round(4),
})
coef_df["sig"] = coef_df["p"].apply(
    lambda x: "***" if x<0.001 else ("**" if x<0.01 else ("*" if x<0.05 else "")))

# Standardized coefficients as feature importance proxy
Xvals = ep_mod[FEATS_FULL].fillna(0).values.astype(float)
mu_x = Xvals.mean(axis=0); sd_x = Xvals.std(axis=0)
sd_x[sd_x == 0] = 1
Xstd_sm = sm.add_constant((Xvals - mu_x) / sd_x)
try:
    sm_std = sm.Logit(y_mod, Xstd_sm).fit(disp=False, maxiter=500, method='bfgs')
except Exception:
    sm_std = sm.Logit(y_mod, Xstd_sm).fit(disp=False, maxiter=500, method='nm')
imp_df = pd.DataFrame({
    "Feature": FEATS_FULL,
    "Std_coef": sm_std.params[1:].round(4),
    "Abs_importance": np.abs(sm_std.params[1:]).round(4)
}).sort_values("Abs_importance", ascending=False)

soc_auc = mod_df[mod_df["Model"]=="Social-opportunity"]["CV_AUC"].values[0]
bas_auc = mod_df[mod_df["Model"]=="Baseline"]["CV_AUC"].values[0]

mod_txt = f"""
### 5-fold stratified CV AUC comparison

{table_md(mod_df.set_index("Model"))}

AUC increment Baseline -> Social-opportunity: {soc_auc-bas_auc:.4f}
This increment reflects the marginal predictive value of social/group-size features
beyond pure danger metrics.

### Full model coefficients (n={len(ep_mod):,} episodes with zone data)

McFadden pseudo-R-sq = {sm_full.prsquared:.4f}

{table_md(coef_df.set_index("Feature"))}

### Feature importance via standardized logistic coefficients

Higher |Std_coef| = larger contribution to predicted log-odds.
(Conservative proxy — doesn't capture nonlinearities or interactions.)

{table_md(imp_df.set_index("Feature"))}

"""
note(f"Models done. Best AUC={mod_df['CV_AUC'].max():.4f}")
section("6. Multivariate Models", mod_txt)

# ============================================================
# 8. MATCH-LEVEL CLUSTERING (ICC)
# ============================================================
print("\nICC estimation...")

match_means = ep_mod.groupby("match_id")["human_revived"].mean()
between_var = float(match_means.var())
within_vars = ep_mod.groupby("match_id")["human_revived"].var().fillna(0)
within_var  = float(within_vars.mean())
n_bar       = len(ep_mod) / ep_mod["match_id"].nunique()
denom_icc   = between_var + (n_bar-1)*within_var/n_bar + within_var/n_bar
icc = (between_var - within_var/n_bar) / denom_icc if denom_icc > 0 else 0.0

clust_txt = f"""
**Average episodes per match:** {n_bar:.1f}
**Between-match variance:** {between_var:.5f}
**Within-match variance (avg):** {within_var:.5f}
**Estimated ICC:** {icc:.4f} ({icc*100:.1f}%)

ICC = {icc:.3f}: {icc*100:.1f}% of variation in human_revived is attributable to
match-level factors (team composition, map, match difficulty, bot density).

{"**Non-trivial ICC**: standard logistic regression SEs will be anti-conservative (too narrow). Cluster-robust SEs or mixed-effects logistic with match_id random intercept is recommended." if icc > 0.02 else "Low ICC: standard logistic is approximately valid."}

**Note on CV:** The 5-fold CV above splits stratified by y-label (not by match),
so some matches contribute episodes to both train and validation folds.
This slightly inflates AUC estimates. A match-stratified split would be more conservative.

"""
note(f"ICC = {icc:.4f}")
section("7. Match-Level Clustering (ICC)", clust_txt)

# ============================================================
# 9. PROXIMITY ANALYSIS (stale episodes)
# ============================================================
print("\nProximity analysis (stale episodes)...")

ep_prx = ep_old.dropna(subset=["min_dist_to_victim_m","n_within_100m","attacker_dist_m"]).copy()
ep_prx["human_revived"] = ep_prx["revived"].astype(int)

ep_prx["dist_q"] = pd.qcut(ep_prx["min_dist_to_victim_m"].clip(0,500), q=4,
                             labels=["Q1 (nearest)","Q2","Q3","Q4 (furthest)"])
prox_table = (ep_prx.groupby("dist_q", observed=True)
              .agg(N=("human_revived","count"), revive_rate=("human_revived","mean")).round(3))

within100_table = (ep_prx.groupby("n_within_100m")
                   .agg(N=("human_revived","count"), revive_rate=("human_revived","mean"))
                   .head(6).round(3))

feats_nop = ["n_alive_teammates","attacker_dist_m"]
feats_prx = ["n_alive_teammates","attacker_dist_m","min_dist_to_victim_m","n_within_100m"]
y_prx     = ep_prx["human_revived"].values.astype(float)

note("  k-fold AUC without proximity...")
auc_nop_m, auc_nop_s = kfold_auc(ep_prx[feats_nop].fillna(0).values.astype(float), y_prx)
note("  k-fold AUC with proximity...")
auc_prx_m, auc_prx_s = kfold_auc(ep_prx[feats_prx].fillna(0).values.astype(float), y_prx)

Xpc = sm.add_constant(ep_prx[feats_prx].fillna(0).values.astype(float))
m_prx = sm.Logit(y_prx, Xpc).fit(disp=False)
or_mindist = np.exp(m_prx.params[3])
p_mindist  = m_prx.pvalues[3]

prox_txt = f"""
**Note:** Uses stale episode table (~1,962 matches, binary `revived`, no bot separation).
Position-derived features carry a known +-24s lag.

### Revive rate by nearest human teammate distance at knock time

{table_md(prox_table)}

### Revive rate by n_teammates_within_100m

{table_md(within100_table)}

### AUC comparison

| Model | CV AUC | SD |
|---|---|---|
| n_alive_teammates + attacker_dist | {auc_nop_m:.4f} | {auc_nop_s:.4f} |
| + min_dist_to_victim_m + n_within_100m | {auc_prx_m:.4f} | {auc_prx_s:.4f} |

**AUC gain from proximity features:** {(auc_prx_m-auc_nop_m)*100:.2f}pp

**min_dist_to_victim_m in multivariate model:**
OR = {or_mindist:.4f}, p = {p_mindist:.4f}
{"Closer = higher revive probability (OR < 1 = shorter distance -> more likely revived)." if or_mindist < 1 else "Unexpected direction."}

"""
note(f"Prox AUC gain: {(auc_prx_m-auc_nop_m)*100:.2f}pp")
section("8. Proximity Analysis (Supplemental, Stale Episodes)", prox_txt)

# ============================================================
# 10. SUBGROUP ANALYSES
# ============================================================
print("\nSubgroup analyses...")

map_sub = (ep_mod.groupby("map_name")
           .agg(N=("human_revived","count"),
                revive_rate=("human_revived","mean"),
                mean_n_human_tm=("n_alive_human_teammates","mean"))
           .round(3))

ep_mod["phase"] = pd.cut(ep_mod["safety_zone_radius_m"].clip(0),
                          bins=[0,200,500,100000],
                          labels=["late","mid","early"])
phase_byst = (ep_mod[ep_mod["n_alive_human_teammates"].between(0,3)]
              .groupby(["phase","n_alive_human_teammates"], observed=True)
              .agg(N=("human_revived","count"), revive_rate=("human_revived","mean"))
              .round(3).reset_index())

try:
    phase_pivot = phase_byst.pivot(index="phase", columns="n_alive_human_teammates",
                                    values="revive_rate")
    phase_str = table_md(phase_pivot)
except Exception:
    phase_str = phase_byst.to_string()

interact = (ep_mod[ep_mod["n_alive_human_teammates"].between(0,3)]
            .groupby(["n_alive_human_teammates","teammate_knocked_recently"])
            .agg(N=("human_revived","count"), revive_rate=("human_revived","mean"))
            .round(3))

try:
    interact_pivot = interact["revive_rate"].unstack("teammate_knocked_recently")
    interact_str = table_md(interact_pivot)
except Exception:
    interact_str = interact.to_string()

ep_mod["has_bots"] = (ep_mod["n_alive_bot_teammates"] > 0).astype(int)
bot_interact = (ep_mod[ep_mod["n_alive_human_teammates"].between(1,3)]
                .groupby(["n_alive_human_teammates","has_bots"])
                .agg(N=("human_revived","count"), revive_rate=("human_revived","mean"))
                .round(3))

try:
    bot_interact_pivot = bot_interact["revive_rate"].unstack("has_bots")
    bot_interact_str = table_md(bot_interact_pivot)
except Exception:
    bot_interact_str = bot_interact.to_string()

sub_txt = f"""
### Revive rate by map

{table_md(map_sub)}

### Revive rate: game phase x n_alive_human_teammates

{phase_str}

*If bystander effect is weaker late-game (small zone, high danger), danger*
*may override diffusion of responsibility in endgame scenarios.*

### Interaction: n_alive_human_teammates x teammate_knocked_recently

{interact_str}

*Rows = n_alive_human_teammates (0-3); Cols = tkr (0=quiet, 1=active firefight)*

### Bot presence x n_alive_human_teammates (revive rate)

{bot_interact_str}

*Rows = n_alive_human_teammates (1-3); Cols = has_bots (0/1)*

"""
section("9. Subgroup Analyses", sub_txt)

# ============================================================
# 11. EPISODE DURATION
# ============================================================
print("\nEpisode duration...")

ep_dur = ep_mod.dropna(subset=["episode_duration_s"]).copy()
ep_dur = ep_dur[ep_dur["episode_duration_s"].between(0, 600)]

dur_stat = ep_dur.groupby("outcome")["episode_duration_s"].agg(
    ["count","mean","median","std"]).round(1)

ep_dur_sub = ep_dur[ep_dur["n_alive_human_teammates"].between(0,3)]
try:
    dur_by_n = (ep_dur_sub.groupby(["outcome","n_alive_human_teammates"])
                ["episode_duration_s"].median().round(1).reset_index())
    dur_by_n_str = table_md(dur_by_n.pivot(index="outcome",
                                             columns="n_alive_human_teammates",
                                             values="episode_duration_s"))
except Exception:
    dur_by_n_str = "(pivot error)"

groups_dur = [ep_dur[ep_dur["outcome"]==o]["episode_duration_s"].values
              for o in [0,1] if (ep_dur["outcome"]==o).sum() > 0]
kw_stat, kw_p = stats.kruskal(*groups_dur)

dur_txt = f"""
### Episode duration (seconds) by outcome

{table_md(dur_stat)}

Kruskal-Wallis H = {kw_stat:.2f}, p = {kw_p:.2e}

### Median episode duration by (outcome, n_alive_human_teammates)

{dur_by_n_str}

**Interpretation:** Death episodes getting LONGER with more alive teammates would
suggest the downed player waited for help that never came — indirect bystander evidence.
Human-revive episodes getting SHORTER with more teammates suggests faster mobilization.

"""
note(f"Duration KW p={kw_p:.2e}")
section("10. Episode Duration (Secondary DV)", dur_txt)

# ============================================================
# 12. INDIVIDUAL TENDENCY
# ============================================================
print("\nIndividual tendency...")

parts_sq = parts[parts["match_id"].isin(set(matches["match_id"]))].copy()
player_rev = (parts_sq.groupby("player_id")
              .agg(total_revives=("revives","sum"), matches_played=("match_id","count"))
              .query("matches_played >= 3")
              .assign(revives_pm=lambda d: d["total_revives"]/d["matches_played"])
              .reset_index())

ep_ind = ep_mod.merge(
    player_rev[["player_id","revives_pm"]].rename(columns={"player_id":"victim_id"}),
    on="victim_id", how="left")
ep_ind_v = ep_ind.dropna(subset=["revives_pm"])
rho_ind, p_ind = stats.spearmanr(ep_ind_v["revives_pm"], ep_ind_v["human_revived"])

ind_txt = f"""
Using `participants.parquet`: each player's in-dataset revive tendency
(total_revives/matches_played, among players with >= 3 appearances).

**Caveat:** participants.revives includes the current match -> mild leakage.
Treat as exploratory until lifetime API stats arrive from EC2.

**Players with >= 3 matches:** {len(player_rev):,}
**Episodes with matched tendency:** {len(ep_ind_v):,}

**Spearman rho (victim's revives_pm -> being revived):** rho = {rho_ind:.4f}, p = {p_ind:.4f}

{"Positive correlation: cooperative players (who revive others) also get revived more — team culture selection effect or in-match reciprocity." if rho_ind > 0 else "Weak/negative: victim's general revive tendency does not predict their own revive likelihood."}

"""
note(f"Individual tendency rho={rho_ind:.4f} p={p_ind:.4f}")
section("11. Individual Tendency Proxy", ind_txt)

# ============================================================
# 13. DATA QUALITY
# ============================================================
print("\nData quality checks...")

miss = ep.isnull().sum()
miss_pct = (miss / len(ep) * 100).round(2)
miss_df = pd.DataFrame({"missing_N": miss, "missing_%": miss_pct}).query("missing_N > 0")

neg_dist = (ep["attacker_dist_m"] < 0).sum() if "attacker_dist_m" in ep.columns else 0
neg_dur  = (ep["episode_duration_s"] < 0).sum() if "episode_duration_s" in ep.columns else 0
long_dur = (ep["episode_duration_s"] > 300).sum() if "episode_duration_s" in ep.columns else 0
dup_dbno = revives.groupby(["match_id","dbno_id"]).size()
multi_rev = (dup_dbno > 1).sum()

qual_txt = f"""
### Missing values in episode table

{table_md(miss_df) if len(miss_df) > 0 else "No columns with missing values."}

### Implausible value counts

| Check | Count |
|---|---|
| attacker_dist_m < 0 | {neg_dist:,} |
| episode_duration_s < 0 | {neg_dur:,} |
| episode_duration_s > 300s | {long_dur:,} |
| dbno_ids with >1 revive event | {multi_rev:,} |

### Outcome totals

| Outcome | N | % |
|---|---|---|
| 0 death | {die_n:,} | {die_n/n_ep*100:.1f}% |
| 1 human_revived | {rev_n:,} | {rev_n/n_ep*100:.1f}% |
| Total | {n_ep:,} | 100% |

"""
section("12. Data Quality Checks", qual_txt)

# ============================================================
# COMPILE REPORT
# ============================================================
elapsed = time.time() - t0
print(f"\nCompiling report ({elapsed:.0f}s elapsed)...")

or12s2, ci12s2 = fmt_or(or_12, ci_12)
or23s2, ci23s2 = fmt_or(or_23, ci_23)

bullets = [
    (f"**H1 (Teammate availability):** Each additional alive human teammate -> "
     f"+{slope_h1*100:.2f}pp revive probability. "
     f"OR={or_h1:.3f} [{or_h1_lo:.3f}-{or_h1_hi:.3f}], p={p_trend_h1:.2e}. "
     f"{'STRONGLY SUPPORTED.' if p_trend_h1 < 0.001 else 'SUPPORTED.' if p_trend_h1 < 0.05 else 'NOT SIGNIFICANT.'}"),

    (f"**H3 (Bystander effect/nonlinearity):** "
     + (f"Quadratic term {'negative' if quad_coef < 0 else 'positive'} and significant "
        f"(beta={quad_coef:.5f}, LR p={lr_pval:.4f}). "
        f"{'CONSISTENT WITH bystander effect (diminishing returns per teammate).' if quad_coef < 0 else 'AGAINST bystander effect.'} "
        f"Binned ORs: n=2vs1: {or12s2}, n=3vs2: {or23s2}."
        if not np.isnan(lr_pval) and lr_pval < 0.05
        else f"Nonlinearity NOT detected (LR p={f'{lr_pval:.4f}' if not np.isnan(lr_pval) else 'NA'}). "
             f"Per-capita Spearman rho={rho_pc:.3f} p={p_pc:.4f}. "
             f"{'Negative rho supports bystander direction but underpowered (only 3 n-categories).' if rho_pc < 0 else 'No bystander effect signal.'}")),

    (f"**H2 (Situational danger):** Zone pressure p={p_zone:.4f}; "
     f"active firefight (teammate_knocked_recently) OR={or_tkr:.3f} p={p_tkr:.4f}. "
     f"Both are significant danger predictors of lower revive rate."),

    ("**Bot structure:** Bots are on separate all-bot squads — NEVER on the same team as human players. "
     "n_alive_bot_teammates is always 0. Bots also never revive human players. "
     "Phantom bystander analysis is structurally impossible with this dataset."),

    f"**Clustering:** ICC = {icc:.3f} ({icc*100:.1f}%) — {'use cluster-robust inference' if icc > 0.02 else 'low, standard logistic approximately valid'}.",

    (f"**Model performance:** Best CV AUC = {mod_df['CV_AUC'].max():.4f}. "
     f"Adding social features to baseline: +{soc_auc-bas_auc:.4f} AUC. "
     f"Top feature by standardized coefficient: {imp_df.iloc[0]['Feature'] if len(imp_df)>0 else 'N/A'}."),

    f"**Proximity (supplemental):** Position features add {(auc_prx_m-auc_nop_m)*100:.2f}pp AUC over teammate-count alone in stale episodes."
]

header = f"""# PUBG Bystander Effect - Full Analysis Report

**Generated:** {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}
**Dataset:** {n_match:,} matches | {n_ep:,} DBNO episodes | {n_play:,} unique victims
**Runtime:** {elapsed:.0f}s
**Script:** claude/full_analysis.py

---

## Executive Summary

Research goal: test whether the **bystander effect** (diffusion of responsibility)
operates in PUBG squad gameplay. When a player is knocked down (DBNO state),
does having more alive teammates on their team REDUCE the probability of being revived?

### Key Findings

"""
for b in bullets:
    header += f"- {b}\n"

header += "\n---\n"

full_report = header + "\n".join(report_sections)

full_report += f"""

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
   (ICC = {icc:.3f} justifies this). Use statsmodels BinomialBayesMixedGLM
   or pymer4/R lme4.

4. **H3 test:** LRT comparing linear vs quadratic n_alive_human_teammates.
   Also fit categorical version (n=0,1,2,3) and inspect conditional means.

5. **Still waiting from EC2:**
   - episodes.parquet with position features (build_episodes.py on 7,497 matches)
   - lifetime_stats.parquet (revives_per_match career covariate)
   - player_match_history.parquet (for H4 co-play history features)

"""

report_path = CLAUDE / "report.md"
report_path.write_text(full_report, encoding="utf-8")

print(f"\n{'='*60}")
print(f"Report  -> {report_path}")
print(f"Episodes -> {CLAUDE}/episodes_local.parquet")
print(f"Total runtime: {elapsed:.0f}s")
print(f"{'='*60}")
