# ============================================================
# PUBG Bystander Effect — Predicting DBNO Revival
# Data Science Course Final Project
# ============================================================
# Research question: Can we predict whether a knocked-down PUBG player
# will be revived by their teammates? Do social group-size features
# improve prediction beyond situational danger features?
# ============================================================

# == IMPORTS ==
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")  # non-interactive backend (no display needed)
import warnings
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    confusion_matrix,
    f1_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")

FIGURES = Path("claude/figures")
FIGURES.mkdir(exist_ok=True)
SEED = 42

# ============================================================
# 1. LOAD DATA
# ============================================================
# episodes_local.parquet: built from 3,004 PUBG squad matches.
# Each row = one DBNO event (player knocked into crawling state).
# Target: did a human teammate revive them (1) or did they die (0)?
print("=" * 60)
print("1. LOADING DATA")
print("=" * 60)
ep = pd.read_parquet("claude/episodes_local.parquet")
print(f"Episodes: {len(ep):,}   Matches: {ep['match_id'].nunique():,}")

# Drop ~0.3% rows missing zone data (these matches had no game_state events)
ep = ep.dropna(
    subset=[
        "attacker_dist_m",
        "dist_to_zone_edge_m",
        "safety_zone_radius_m",
        "elapsed_time_s",
        "num_alive_players",
    ]
).copy()
print(f"After dropping missing zone rows: {len(ep):,} episodes remain")

n_revived = ep["human_revived"].sum()
print(
    f"Revive rate: {n_revived:,}/{len(ep):,} = {n_revived / len(ep) * 100:.1f}%  "
    f"(class imbalance: majority=died, minority=revived)"
)

# ============================================================
# 2. FEATURE ENGINEERING
# ============================================================
print("\n" + "=" * 60)
print("2. FEATURE ENGINEERING")
print("=" * 60)

# Log-transform attacker distance: right-skewed (range 0–800m)
ep["log_attacker_dist_m"] = np.log1p(ep["attacker_dist_m"])

# Binary zone-pressure flag: 1 = victim was outside the shrinking safe zone
ep["outside_zone"] = (ep["dist_to_zone_edge_m"] > 0).astype(int)

# Quadratic teammate count: tests nonlinear (diminishing-returns) bystander effect
ep["n_alive_human_tm_sq"] = ep["n_alive_human_teammates"] ** 2

# One-hot encode map_name (9 PUBG maps; drop_first avoids dummy-variable trap)
map_dummies = pd.get_dummies(ep["map_name"], prefix="map", drop_first=True)
ep = pd.concat([ep, map_dummies], axis=1)
map_cols = list(map_dummies.columns)

# --- Feature sets ---
FEATS_DANGER = [  # situational danger only (baseline)
    "log_attacker_dist_m",
    "outside_zone",
    "safety_zone_radius_m",
    "elapsed_time_s",
    "num_alive_players",
    "teammate_knocked_recently",
]
FEATS_SOCIAL = [  # social / group-size features
    "n_alive_human_teammates",
    "n_other_downed_teammates",
    "n_alive_human_tm_sq",
]
FEATS_ALL = FEATS_DANGER + FEATS_SOCIAL + map_cols

print(f"Danger features ({len(FEATS_DANGER)}): {FEATS_DANGER}")
print(f"Social features ({len(FEATS_SOCIAL)}): {FEATS_SOCIAL}")
print(f"Map dummies     ({len(map_cols)}):      {map_cols}")
print(f"Total features: {len(FEATS_ALL)}")

# ============================================================
# 3. TRAIN / TEST SPLIT — BY MATCH (avoid leakage)
# ============================================================
print("\n" + "=" * 60)
print("3. TRAIN/TEST SPLIT (by match_id)")
print("=" * 60)
# CRITICAL: split by match, not by episode.
# Episodes from the same match share context (team comp, map, timing).
# A random episode split would let the model "see" the same match in
# both train and test → inflated (leaky) performance estimates.
unique_matches = np.array(ep["match_id"].unique())
np.random.seed(SEED)
np.random.shuffle(unique_matches)
n_train_m = int(len(unique_matches) * 0.80)

train_matches = set(unique_matches[:n_train_m])
test_matches = set(unique_matches[n_train_m:])

ep_train = ep[ep["match_id"].isin(train_matches)].copy()
ep_test = ep[ep["match_id"].isin(test_matches)].copy()

y_train = ep_train["human_revived"].values.astype(int)
y_test = ep_test["human_revived"].values.astype(int)
groups = ep_train["match_id"].values  # for GroupKFold

print(
    f"Train: {len(ep_train):,} episodes from {len(train_matches):,} matches  "
    f"(revive={y_train.mean() * 100:.1f}%)"
)
print(
    f"Test:  {len(ep_test):,}  episodes from {len(test_matches):,}  matches  "
    f"(revive={y_test.mean() * 100:.1f}%)"
)

# ============================================================
# 4. PREPROCESSING — STANDARDISE FOR LOGISTIC REGRESSION
# ============================================================
# StandardScaler (mean=0, std=1) is needed for Logistic Regression so that
# gradient descent converges and coefficients are comparable.
# Random Forest is scale-invariant — we pass raw values to it.
scaler_all = StandardScaler().fit(ep_train[FEATS_ALL].fillna(0))
scaler_danger = StandardScaler().fit(ep_train[FEATS_DANGER].fillna(0))

X_train_all = scaler_all.transform(ep_train[FEATS_ALL].fillna(0))
X_test_all = scaler_all.transform(ep_test[FEATS_ALL].fillna(0))
X_train_danger = scaler_danger.transform(ep_train[FEATS_DANGER].fillna(0))
X_test_danger = scaler_danger.transform(ep_test[FEATS_DANGER].fillna(0))

# Raw (unscaled) for Random Forest
X_train_rf = ep_train[FEATS_ALL].fillna(0).values
X_test_rf = ep_test[FEATS_ALL].fillna(0).values

# ============================================================
# 5. FEATURE SELECTION VIA RANDOM FOREST IMPORTANCE
# ============================================================
# Train a Random Forest on the full training set, rank features by
# mean decrease in impurity, then select top-K for a reduced LR model.
# This satisfies the "dimensionality reduction / feature selection" requirement.
print("\n" + "=" * 60)
print("5. FEATURE SELECTION — RF IMPORTANCE")
print("=" * 60)

rf_for_selection = RandomForestClassifier(
    n_estimators=200,
    max_depth=12,
    min_samples_leaf=20,
    class_weight="balanced",
    random_state=SEED,
    n_jobs=-1,
)
rf_for_selection.fit(X_train_rf, y_train)

importance_df = (
    pd.DataFrame(
        {"feature": FEATS_ALL, "importance": rf_for_selection.feature_importances_}
    )
    .sort_values("importance", ascending=False)
    .reset_index(drop=True)
)

print("Feature importance (all features):")
print(importance_df.to_string(index=False))

TOP_K = 5
top_features = importance_df.head(TOP_K)["feature"].tolist()
print(f"\nSelected top-{TOP_K} features: {top_features}")

scaler_sel = StandardScaler().fit(ep_train[top_features].fillna(0))
X_train_sel = scaler_sel.transform(ep_train[top_features].fillna(0))
X_test_sel = scaler_sel.transform(ep_test[top_features].fillna(0))

# ============================================================
# 6. HYPERPARAMETER TUNING — RANDOM FOREST (via GroupKFold CV)
# ============================================================
# We tune max_depth and min_samples_leaf using 5-fold GroupKFold CV.
# GroupKFold ensures all episodes from the same match stay in the same fold.
print("\n" + "=" * 60)
print("6. HYPERPARAMETER TUNING — RANDOM FOREST")
print("=" * 60)

gkf = GroupKFold(n_splits=5)

rf_candidates = [
    {"n_estimators": 200, "max_depth": 8, "min_samples_leaf": 20},
    {"n_estimators": 200, "max_depth": 12, "min_samples_leaf": 20},
    {"n_estimators": 200, "max_depth": 12, "min_samples_leaf": 50},
    {"n_estimators": 300, "max_depth": 12, "min_samples_leaf": 20},
    {"n_estimators": 300, "max_depth": None, "min_samples_leaf": 50},
]

rf_tuning_results = []
for p in rf_candidates:
    fold_aucs = []
    for tr_idx, val_idx in gkf.split(X_train_rf, y_train, groups):
        rf = RandomForestClassifier(
            class_weight="balanced", random_state=SEED, n_jobs=-1, **p
        )
        rf.fit(X_train_rf[tr_idx], y_train[tr_idx])
        prob = rf.predict_proba(X_train_rf[val_idx])[:, 1]
        fold_aucs.append(roc_auc_score(y_train[val_idx], prob))
    mean_auc = np.mean(fold_aucs)
    rf_tuning_results.append({**p, "cv_auc": round(mean_auc, 4)})
    print(
        f"  n={p['n_estimators']} depth={str(p['max_depth']):<5} "
        f"leaf={p['min_samples_leaf']}  ->  CV AUC={mean_auc:.4f}"
    )

tuning_df = pd.DataFrame(rf_tuning_results).sort_values("cv_auc", ascending=False)
best_rf_p = tuning_df.iloc[0].to_dict()
# pandas may read None as NaN float; convert back for sklearn
_md = best_rf_p["max_depth"]
best_rf_max_depth = (
    None if (_md is None or (isinstance(_md, float) and np.isnan(_md))) else int(_md)
)
best_rf_n_est = int(best_rf_p["n_estimators"])
best_rf_leaf = int(best_rf_p["min_samples_leaf"])
print(
    f"\nBest RF: n_estimators={best_rf_n_est}, "
    f"max_depth={best_rf_max_depth}, "
    f"min_samples_leaf={best_rf_leaf}, "
    f"CV AUC={best_rf_p['cv_auc']:.4f}"
)

# ============================================================
# 7. HYPERPARAMETER TUNING — LOGISTIC REGRESSION (regularisation C)
# ============================================================
print("\n" + "=" * 60)
print("7. HYPERPARAMETER TUNING — LOGISTIC REGRESSION (C)")
print("=" * 60)

lr_candidates = [0.01, 0.1, 1.0, 10.0]
lr_tuning_results = []

for c_val in lr_candidates:
    fold_aucs = []
    for tr_idx, val_idx in gkf.split(X_train_all, y_train, groups):
        lr = LogisticRegression(
            C=c_val, class_weight="balanced", max_iter=500, random_state=SEED
        )
        lr.fit(X_train_all[tr_idx], y_train[tr_idx])
        prob = lr.predict_proba(X_train_all[val_idx])[:, 1]
        fold_aucs.append(roc_auc_score(y_train[val_idx], prob))
    mean_auc = np.mean(fold_aucs)
    lr_tuning_results.append({"C": c_val, "cv_auc": round(mean_auc, 4)})
    print(f"  C={c_val:<6}  ->  CV AUC={mean_auc:.4f}")

lr_tuning_df = pd.DataFrame(lr_tuning_results).sort_values("cv_auc", ascending=False)
best_C = float(lr_tuning_df.iloc[0]["C"])
print(f"Best LR: C={best_C}")

# ============================================================
# 8. DEFINE FINAL MODELS
# ============================================================
# class_weight="balanced": reweights minority class (revived=1) by n_majority/n_minority
# to compensate for the 71%/29% class imbalance.
models = {
    "LR_danger_only": {
        "label": "Logistic Regression\n(danger features only)",
        "model": LogisticRegression(
            C=best_C, class_weight="balanced", max_iter=500, random_state=SEED
        ),
        "X_train": X_train_danger,
        "X_test": X_test_danger,
    },
    "LR_full": {
        "label": "Logistic Regression\n(all features)",
        "model": LogisticRegression(
            C=best_C, class_weight="balanced", max_iter=500, random_state=SEED
        ),
        "X_train": X_train_all,
        "X_test": X_test_all,
    },
    "LR_selected": {
        "label": f"Logistic Regression\n(top-{TOP_K} selected features)",
        "model": LogisticRegression(
            C=best_C, class_weight="balanced", max_iter=500, random_state=SEED
        ),
        "X_train": X_train_sel,
        "X_test": X_test_sel,
    },
    "RandomForest": {
        "label": "Random Forest\n(tuned)",
        "model": RandomForestClassifier(
            n_estimators=best_rf_n_est,
            max_depth=best_rf_max_depth,
            min_samples_leaf=best_rf_leaf,
            class_weight="balanced",
            random_state=SEED,
            n_jobs=-1,
        ),
        "X_train": X_train_rf,
        "X_test": X_test_rf,
    },
}

# ============================================================
# 9. K-FOLD CV MODEL COMPARISON (GroupKFold by match)
# ============================================================
print("\n" + "=" * 60)
print("9. 5-FOLD GROUPKFOLD CV — MODEL COMPARISON")
print("=" * 60)

cv_results = {}
for name, info in models.items():
    Xt, yt, m = info["X_train"], y_train, info["model"]
    aucs, f1s, accs = [], [], []
    for tr_idx, val_idx in gkf.split(Xt, yt, groups):
        m.fit(Xt[tr_idx], yt[tr_idx])
        prob = m.predict_proba(Xt[val_idx])[:, 1]
        label = (prob >= 0.5).astype(int)
        aucs.append(roc_auc_score(yt[val_idx], prob))
        f1s.append(f1_score(yt[val_idx], label, average="weighted", zero_division=0))
        accs.append(accuracy_score(yt[val_idx], label))
    cv_results[name] = {
        "AUC_mean": np.mean(aucs),
        "AUC_sd": np.std(aucs),
        "F1_mean": np.mean(f1s),
        "F1_sd": np.std(f1s),
        "Acc_mean": np.mean(accs),
    }
    print(
        f"  {name:<20}  AUC={np.mean(aucs):.4f}±{np.std(aucs):.4f}  "
        f"F1={np.mean(f1s):.4f}  Acc={np.mean(accs):.4f}"
    )

cv_df = (
    pd.DataFrame(cv_results)
    .T.assign(
        AUC_CI=lambda d: d.apply(
            lambda r: f"{r['AUC_mean']:.4f} ± {r['AUC_sd']:.4f}", axis=1
        )
    )[["AUC_CI", "F1_mean", "Acc_mean"]]
    .rename(
        columns={
            "AUC_CI": "CV AUC (mean±SD)",
            "F1_mean": "CV F1 (weighted)",
            "Acc_mean": "CV Accuracy",
        }
    )
)
print("\nCV Comparison Table:")
print(cv_df.to_string())
cv_df.to_csv("claude/cv_comparison.csv")

best_model_name = max(cv_results, key=lambda k: cv_results[k]["AUC_mean"])
print(f"\nBest model by CV AUC: {best_model_name}")

# ============================================================
# 10. FINAL MODEL — TRAIN ON FULL TRAIN SET, EVALUATE ON TEST SET
# ============================================================
print("\n" + "=" * 60)
print("10. FINAL EVALUATION ON HELD-OUT TEST SET")
print("=" * 60)

test_results = {}
for name, info in models.items():
    m = info["model"]
    m.fit(info["X_train"], y_train)
    prob = m.predict_proba(info["X_test"])[:, 1]
    label = (prob >= 0.5).astype(int)
    test_results[name] = {
        "AUC": roc_auc_score(y_test, prob),
        "F1_w": f1_score(y_test, label, average="weighted", zero_division=0),
        "F1_mac": f1_score(y_test, label, average="macro", zero_division=0),
        "Acc": accuracy_score(y_test, label),
        "prob": prob,
        "label": label,
    }
    print(
        f"  {name:<20}  AUC={test_results[name]['AUC']:.4f}  "
        f"F1_weighted={test_results[name]['F1_w']:.4f}  "
        f"Acc={test_results[name]['Acc']:.4f}"
    )

test_df = pd.DataFrame(
    {
        k: {kk: vv for kk, vv in v.items() if kk != "prob" and kk != "label"}
        for k, v in test_results.items()
    }
).T.round(4)
test_df.to_csv("claude/test_results.csv")
print("\nTest results saved to claude/test_results.csv")

# ============================================================
# 11. MODEL INTERPRETABILITY
# ============================================================
print("\n" + "=" * 60)
print("11. MODEL INTERPRETABILITY")
print("=" * 60)

# 11a: Logistic Regression standardised coefficients (LR_full)
lr_full_model = models["LR_full"]["model"]
coef_df = pd.DataFrame(
    {
        "feature": FEATS_ALL,
        "coef_std": lr_full_model.coef_[0].round(4),
        "OR": np.exp(lr_full_model.coef_[0]).round(4),
    }
).sort_values("coef_std", key=abs, ascending=False)
print("\nLogistic Regression (full model) — top 10 standardised coefficients:")
print(coef_df.head(10).to_string(index=False))
coef_df.to_csv("claude/lr_coefficients.csv", index=False)

# 11b: RF importance (already computed in step 5)
print("\nRF Feature importance (top 10):")
print(importance_df.head(10).to_string(index=False))

# ============================================================
# 12. FIGURES
# ============================================================
print("\n" + "=" * 60)
print("12. GENERATING FIGURES")
print("=" * 60)

# ---- Figure 1: Descriptive — revive rate by n_alive_human_teammates ----
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

ep_plot = ep[ep["n_alive_human_teammates"].between(0, 3)].copy()
grp = (
    ep_plot.groupby("n_alive_human_teammates")["human_revived"]
    .agg(["mean", "sem", "count"])
    .reset_index()
)
grp.columns = ["n_tm", "rate", "se", "N"]

ax = axes[0]
colors_bar = ["#d73027", "#fc8d59", "#4575b4", "#313695"]
bars = ax.bar(
    grp["n_tm"],
    grp["rate"] * 100,
    color=colors_bar,
    alpha=0.85,
    width=0.6,
    edgecolor="white",
    linewidth=0.8,
)
ax.errorbar(
    grp["n_tm"],
    grp["rate"] * 100,
    yerr=grp["se"] * 1.96 * 100,
    fmt="none",
    color="black",
    capsize=5,
    linewidth=1.8,
)
for bar, row in zip(bars, grp.itertuples()):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 0.7,
        f"{row.rate * 100:.1f}%\n(N={row.N / 1000:.0f}k)",
        ha="center",
        va="bottom",
        fontsize=8.5,
        fontweight="bold",
    )
ax.set_xlabel("Alive human teammates at knock time", fontsize=11)
ax.set_ylabel("Human revive rate (%)", fontsize=11)
ax.set_title("A. Revive rate by teammate availability", fontsize=11, fontweight="bold")
ax.set_ylim(0, 47)
ax.set_xticks([0, 1, 2, 3])
ax.spines[["top", "right"]].set_visible(False)

ax2 = axes[1]
sub = grp[grp["n_tm"] > 0].copy()
sub["per_capita"] = sub["rate"] * 100 / sub["n_tm"]
ax2.plot(
    sub["n_tm"],
    sub["per_capita"],
    "o-",
    color="#4575b4",
    linewidth=2.5,
    markersize=10,
    markerfacecolor="white",
    markeredgewidth=2.5,
)
ax2.fill_between(sub["n_tm"], sub["per_capita"], alpha=0.12, color="#4575b4")
for _, row in sub.iterrows():
    ax2.annotate(
        f"{row['per_capita']:.1f}%",
        xy=(row["n_tm"], row["per_capita"]),
        xytext=(0, 11),
        textcoords="offset points",
        ha="center",
        fontsize=9.5,
        fontweight="bold",
        color="#4575b4",
    )
ax2.set_xlabel("Alive human teammates at knock time", fontsize=11)
ax2.set_ylabel("Per-capita revive contribution (%)", fontsize=11)
ax2.set_title(
    "B. Per-capita contribution — bystander effect", fontsize=11, fontweight="bold"
)
ax2.set_xticks([1, 2, 3])
ax2.set_ylim(0, 27)
ax2.spines[["top", "right"]].set_visible(False)

plt.tight_layout()
plt.savefig(FIGURES / "fig1_descriptive.png", dpi=150, bbox_inches="tight")
plt.close()
print("  Saved fig1_descriptive.png")

# ---- Figure 2: ROC curves ----
fig, ax = plt.subplots(figsize=(6.5, 5.5))
palette = {
    "LR_danger_only": ("#aaaaaa", "--", 1.5),
    "LR_full": ("#e66101", "-", 2.0),
    "LR_selected": ("#fdb863", "-", 1.5),
    "RandomForest": ("#1a9850", "-", 2.8),
}
for name, res in test_results.items():
    fpr, tpr, _ = roc_curve(y_test, res["prob"])
    clr, ls, lw = palette[name]
    short_label = models[name]["label"].replace("\n", " ")
    ax.plot(
        fpr,
        tpr,
        color=clr,
        linestyle=ls,
        linewidth=lw,
        label=f"{short_label}  (AUC={res['AUC']:.3f})",
    )
ax.plot([0, 1], [0, 1], "k:", linewidth=1, label="Chance (AUC=0.500)")
ax.set_xlabel("False Positive Rate (1 – Specificity)", fontsize=11)
ax.set_ylabel("True Positive Rate (Sensitivity)", fontsize=11)
ax.set_title(
    "ROC curves — all models (held-out test set)", fontsize=12, fontweight="bold"
)
ax.legend(loc="lower right", fontsize=8.5)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig(FIGURES / "fig2_roc_curves.png", dpi=150, bbox_inches="tight")
plt.close()
print("  Saved fig2_roc_curves.png")

# ---- Figure 3: RF feature importance ----
fig, ax = plt.subplots(figsize=(7.5, 5.5))
top15 = importance_df.head(15).copy()
clrs = ["#1a9850" if f in FEATS_SOCIAL else "#4575b4" for f in top15["feature"]]
feat_rename = {
    "n_alive_human_teammates": "n_alive_human_teammates  ★",
    "n_other_downed_teammates": "n_other_downed_teammates",
    "n_alive_human_tm_sq": "n_alive_human_tm²  (nonlinear)",
    "log_attacker_dist_m": "log(attacker_distance)",
    "num_alive_players": "num_alive_players",
    "teammate_knocked_recently": "teammate_knocked_recently",
    "safety_zone_radius_m": "safety_zone_radius",
    "elapsed_time_s": "elapsed_time",
    "outside_zone": "outside_zone",
}
top15["label"] = top15["feature"].map(lambda f: feat_rename.get(f, f))
ax.barh(
    range(len(top15)),
    top15["importance"][::-1].values,
    color=clrs[::-1],
    edgecolor="white",
    linewidth=0.5,
)
ax.set_yticks(range(len(top15)))
ax.set_yticklabels(top15["label"][::-1].tolist(), fontsize=9)
ax.set_xlabel("Mean Decrease in Impurity (feature importance)", fontsize=11)
ax.set_title("Random Forest — Feature Importance", fontsize=12, fontweight="bold")
legend_handles = [
    mpatches.Patch(color="#1a9850", label="Social / group-size"),
    mpatches.Patch(color="#4575b4", label="Danger / situational"),
]
ax.legend(handles=legend_handles, loc="lower right", fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig(FIGURES / "fig3_feature_importance.png", dpi=150, bbox_inches="tight")
plt.close()
print("  Saved fig3_feature_importance.png")

# ---- Figure 4: Confusion matrices ----
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
for ax, name in zip(axes, ["LR_full", "RandomForest"]):
    cm = confusion_matrix(y_test, test_results[name]["label"], normalize="true")
    disp = ConfusionMatrixDisplay(cm, display_labels=["Died (0)", "Revived (1)"])
    disp.plot(ax=ax, colorbar=False, cmap="Blues")
    short = models[name]["label"].replace("\n", " ")
    ax.set_title(
        f"{short}\nTest AUC = {test_results[name]['AUC']:.3f}",
        fontsize=10,
        fontweight="bold",
    )
plt.suptitle("Normalised confusion matrices — test set", fontsize=12, y=1.03)
plt.tight_layout()
plt.savefig(FIGURES / "fig4_confusion_matrices.png", dpi=150, bbox_inches="tight")
plt.close()
print("  Saved fig4_confusion_matrices.png")

# ---- Figure 5: LR coefficient plot ----
fig, ax = plt.subplots(figsize=(7.5, 5))
top_coef = coef_df.head(12).copy()
clrs_coef = ["#1a9850" if f in FEATS_SOCIAL else "#4575b4" for f in top_coef["feature"]]
bars = ax.barh(
    range(len(top_coef)),
    top_coef["coef_std"][::-1].values,
    color=clrs_coef[::-1],
    edgecolor="white",
    linewidth=0.5,
)
ax.axvline(0, color="black", linewidth=1)
ax.set_yticks(range(len(top_coef)))
ax.set_yticklabels(
    [feat_rename.get(f, f) for f in top_coef["feature"][::-1]], fontsize=9
)
ax.set_xlabel(
    "Standardised logistic coefficient\n(positive = higher revive probability)",
    fontsize=10,
)
ax.set_title(
    "Logistic Regression (all features)\nStandardised coefficients",
    fontsize=12,
    fontweight="bold",
)
legend_handles = [
    mpatches.Patch(color="#1a9850", label="Social features"),
    mpatches.Patch(color="#4575b4", label="Danger features"),
]
ax.legend(handles=legend_handles, loc="lower right", fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig(FIGURES / "fig5_lr_coefficients.png", dpi=150, bbox_inches="tight")
plt.close()
print("  Saved fig5_lr_coefficients.png")

# ============================================================
# 13. PRINT FINAL SUMMARY
# ============================================================
print("\n" + "=" * 60)
print("FINAL SUMMARY")
print("=" * 60)
print("\nCV results:")
print(cv_df.to_string())
print("\nTest set results:")
print(test_df[["AUC", "F1_w", "Acc"]].to_string())

danger_auc = cv_results["LR_danger_only"]["AUC_mean"]
full_auc = cv_results["LR_full"]["AUC_mean"]
rf_auc = cv_results["RandomForest"]["AUC_mean"]
print(f"\nKey numbers for report:")
print(f"  AUC increment (LR danger -> LR full): +{(full_auc - danger_auc) * 100:.2f}pp")
print(f"  Best model CV AUC:  {rf_auc:.4f} (RandomForest)")
print(f"  Best model test AUC: {test_results['RandomForest']['AUC']:.4f}")
print(f"  Top feature: {importance_df.iloc[0]['feature']}")
print(
    f"  Social features in top-5: "
    f"{sum(f in FEATS_SOCIAL for f in top_features)}/{TOP_K}"
)

print("\nAll outputs saved to claude/")
print("Figures: claude/figures/fig1–5.png")
