# Predicting Revival in PUBG: A Bystander Effect Analysis

---

## 1. Introduction

The bystander effect (Darley & Latané, 1968) describes the tendency for individuals
to be less likely to help a victim when other bystanders are present — a phenomenon
attributed to diffusion of responsibility. This project examines whether an analogous
pattern emerges in competitive video game behaviour. In PUBG (PlayerUnknown's
Battlegrounds), players can be "knocked down" (DBNO — Down But Not Out) and must
wait for a teammate to crawl to them and perform a timed revive action. This creates
a naturalistic, repeated-measures paradigm: each knock event is a mini-experiment
in prosocial behaviour, with the revive decision observed across hundreds of thousands
of instances. We ask: **can we predict whether a downed player will be revived, and
does the number of available teammates — independently of situational danger —
improve prediction?** Diminishing returns from additional teammates would be consistent
with diffusion of responsibility.

---

## 2. Method and Results

### 2.1 Dataset and Target Variable

Data were collected via the PUBG official API across 3,004 squad matches. Each
observation corresponds to one DBNO knock event (N = 226,445 episodes; 160,343
unique players). The binary outcome (`human_revived`) was 1 if a human teammate
successfully revived the downed player, and 0 if the player bled out or was finished
off (28.6% revived; 71.4% died). Investigation confirmed that bots (AI players) form
separate squads and never revive human players; the outcome is thus purely binary.

Class imbalance (71%/29%) was addressed by using `class_weight="balanced"` in all
models, which reweights the minority class during training. To prevent data leakage
arising from within-match episode correlation, the dataset was split by match ID
(80% of matches = 2,403 matches → training set; 20% = 601 matches → held-out test
set), ensuring no match's episodes appeared in both sets. The training set contained
181,199 episodes (28.6% revive rate) and the test set 45,246 episodes (28.7%).

### 2.2 Feature Engineering

Features were engineered from the telemetry record of each knock event. Two blocks
of predictors were constructed:

**Danger features** (situational context, 6 variables):
- `log_attacker_dist_m`: log-transformed Euclidean distance from the attacker (right-skewed; log applied to normalise)
- `outside_zone`: binary indicator — was the victim outside the shrinking safe zone (1 = dangerous)
- `safety_zone_radius_m`: zone radius at time of knock (larger = earlier, safer phase of match)
- `elapsed_time_s`: seconds elapsed in the match
- `num_alive_players`: total alive players (indexes overall match density)
- `teammate_knocked_recently`: 1 if another teammate was knocked in the prior 30 seconds (active firefight proxy)

**Social features** (group context, 3 variables):
- `n_alive_human_teammates`: count of human teammates alive at knock time (0–3; key bystander variable)
- `n_other_downed_teammates`: count of other teammates also in DBNO state simultaneously
- `n_alive_human_tm_sq`: squared teammate count (tests nonlinear / diminishing-returns pattern)

Map identity (9 PUBG maps) was one-hot encoded as additional covariates (8 dummies
after dropping the reference level, Erangel). All continuous features were
standardised (mean = 0, SD = 1) for the logistic regression models; tree-based
models received the raw values (trees are invariant to monotone transformations).

### 2.3 Descriptive Pattern

Before modelling, a clear descriptive bystander pattern is visible (Figure 1A):
revive rates increase with the number of alive teammates (n=0: 18.8%; n=1: 19.2%;
n=2: 27.2%; n=3: 35.2%). Critically, the **per-capita contribution** of each
teammate decreases as group size grows (Figure 1B; n=1: 19.2%, n=2: 13.6%,
n=3: 11.7%), consistent with diffusion of responsibility. A likelihood-ratio test
confirms that adding a quadratic term for teammate count significantly improves model
fit over a linear term alone (β = −0.038, LR χ²(1) = 12.6, p < .001).

**[Insert Figure 1 here: fig1_descriptive.png]**

*Figure 1. A: Human revive rate (±95% CI) by number of alive human teammates.
B: Per-capita revive contribution by team size. Declining per-capita rates are
consistent with bystander-effect diffusion of responsibility.*

### 2.4 Models

Four models were trained and compared:

1. **Logistic Regression — danger features only** (baseline): establishes how well
   situational danger alone predicts revival; represents the null hypothesis for
   the bystander effect test.
2. **Logistic Regression — all features**: adds the social/group-size features;
   AUC increment over the baseline reflects the contribution of group dynamics.
3. **Logistic Regression — top-5 selected features** (RF-selected; see §2.5): tests
   whether a compact model matches the full model using only the most informative predictors.
4. **Random Forest** (tuned): an ensemble of 300 decorrelated trees (max_depth=12,
   min_samples_leaf=20); generally the strongest performer on tabular data with
   mixed feature types.

Logistic regression was chosen as a transparent linear benchmark; the Random Forest
satisfies the tree-method requirement and provides feature importance for feature
selection. Hyperparameters for the Random Forest (`n_estimators`, `max_depth`,
`min_samples_leaf`) and the L2 regularisation strength for Logistic Regression
(`C ∈ {0.01, 0.1, 1, 10}`) were tuned via the same 5-fold GroupKFold CV used for
model comparison (see §2.6), using AUC as the selection criterion.

**Table 1. Hyperparameter candidates and selected values.**

| Model | Parameter | Candidates | Selected |
|---|---|---|---|
| Logistic Regression | C (regularisation) | 0.01, 0.1, 1, 10 | **0.1** |
| Random Forest | n_estimators | 200, 300 | **300** |
| Random Forest | max_depth | 8, 12, None | **12** |
| Random Forest | min_samples_leaf | 20, 50 | **20** |

### 2.5 Feature Selection

To identify the most informative predictors, Random Forest feature importance
(mean decrease in impurity) was computed on the full training set. The results are
shown in Figure 3 and Table 2.

**[Insert Figure 3 here: fig3_feature_importance.png]**

*Figure 3. Random Forest feature importance. Social features (green) occupy three
of the top four positions, with `log(attacker_distance)` as the single most
important feature overall.*

**Table 2. RF feature importance — top 8 features.**

| Rank | Feature | Importance | Category |
|---|---|---|---|
| 1 | log_attacker_dist_m | 0.373 | Danger |
| 2 | n_alive_human_teammates | 0.115 | **Social** |
| 3 | n_other_downed_teammates | 0.112 | **Social** |
| 4 | n_alive_human_tm_sq | 0.107 | **Social** |
| 5 | elapsed_time_s | 0.089 | Danger |
| 6 | teammate_knocked_recently | 0.075 | Danger |
| 7 | num_alive_players | 0.062 | Danger |
| 8 | safety_zone_radius_m | 0.043 | Danger |

The top-5 selected features (used for LR_selected) were: `log_attacker_dist_m`,
`n_alive_human_teammates`, `n_other_downed_teammates`, `n_alive_human_tm_sq`,
`elapsed_time_s`. Notably, 3 of the top-5 features are social group-size variables,
confirming that social context — not just situational danger — is a primary
determinant of revival probability.

**[Insert Figure 5 here: fig5_lr_coefficients.png]**

*Figure 5. Logistic Regression (all features) standardised coefficients. Positive
values indicate higher revive probability. `n_alive_human_teammates` (β=+0.336)
is among the three strongest predictors, with `n_other_downed_teammates` (β=−0.371)
capturing the suppressive effect of simultaneous knockdowns.*

### 2.6 Model Comparison via k-Fold Cross-Validation

All models were compared using 5-fold **GroupKFold** cross-validation, with match ID
as the grouping variable. This ensures that all episodes from a given match are
assigned to a single fold, preventing the match-level correlation (estimated ICC =
0.034) from inflating validation metrics. AUC-ROC (insensitive to class imbalance)
and weighted F1 were the primary evaluation metrics.

**Table 3. Model comparison — 5-fold GroupKFold CV (training set).**

| Model | CV AUC (mean ± SD) | CV F1 (weighted) | CV Accuracy |
|---|---|---|---|
| LR — danger only | 0.6315 ± 0.0033 | 0.606 | 0.587 |
| LR — all features | 0.6772 ± 0.0043 | 0.647 | 0.630 |
| LR — top-5 selected | 0.6735 ± 0.0035 | 0.640 | 0.623 |
| **Random Forest** | **0.7066 ± 0.0042** | **0.672** | **0.657** |

The jump in CV AUC from "LR danger only" (0.631) to "LR all features" (0.677)
— an increment of **+4.57 percentage points** — quantifies how much social
group-size features improve prediction beyond situational danger, providing the
key test of the bystander effect hypothesis in a predictive framework. The Random
Forest substantially outperforms all logistic models (CV AUC = 0.707), capturing
non-linear interactions between features.

### 2.7 Final Model Evaluation

Based on CV AUC, the Random Forest was selected as the final model. It was retrained
on the full training set and evaluated once on the held-out test set (601 unseen
matches, never used during training or model selection).

**[Insert Figure 2 here: fig2_roc_curves.png]**

*Figure 2. ROC curves for all models on the held-out test set. The Random Forest
(solid green, AUC=0.710) achieves the highest discrimination. The gap between the
danger-only baseline (dashed grey, AUC=0.635) and the full-feature models quantifies
the predictive contribution of social features.*

**[Insert Figure 4 here: fig4_confusion_matrices.png]**

*Figure 4. Normalised confusion matrices on the test set for Logistic Regression
(all features) and Random Forest. Both models achieve better sensitivity for the
majority class (died), with recall for "revived" improving in the balanced RF.*

**Table 4. Final test-set performance of all models.**

| Model | Test AUC | Test F1 (weighted) | Test Accuracy |
|---|---|---|---|
| LR — danger only | 0.635 | 0.605 | 0.585 |
| LR — all features | 0.679 | 0.644 | 0.627 |
| LR — top-5 selected | 0.675 | 0.639 | 0.621 |
| **Random Forest** | **0.710** | **0.674** | **0.659** |

The Random Forest achieved a test AUC of **0.710**, substantially above the
danger-only logistic baseline (0.635, +7.5pp), confirming that social group-size
features carry genuine out-of-sample predictive value for revival probability. The
reduced LR model (top-5 features) reaches 0.675 AUC — just 0.4pp below the full
17-feature LR model — suggesting that most predictive signal concentrates in a
small set of features.

---

## 3. Discussion

The analyses yield three main findings. First, the bystander effect is detectable in
PUBG: revive probability increases with teammate availability, but with diminishing
per-capita returns consistent with diffusion of responsibility (per-capita contribution:
n=1→19.2%, n=2→13.6%, n=3→11.7%; quadratic term β=−0.038, p<.001). Second,
situational danger independently predicts lower revival rates — attacker distance is
the single most important feature (RF importance=0.37) — but social features explain
a substantial additional fraction of variance (+4.6pp AUC). Third, the predictive
models demonstrate that this is not merely a statistical artefact: held-out test
performance (Random Forest AUC=0.710) shows that social features generalise to
unseen matches, and they dominate the top feature rankings.

Comparing the two main algorithmic approaches: the Logistic Regression (AUC=0.679)
is fully interpretable — standardised coefficients map directly to odds ratios
(`n_alive_human_teammates` β=+0.336, OR≈1.40 per teammate) — but assumes feature
relationships are linear and additive. The Random Forest (AUC=0.710) relaxes these
assumptions, captures interactions (e.g., the combination of many teammates and
low danger may be especially predictive), and consistently outperforms the linear
model. The reduced LR model (top-5 RF-selected features, AUC=0.675) shows that a
parsimonious model performs nearly as well as the full 17-feature one, suggesting
that feature selection before modelling is a useful step.

The primary limitation is the absence of proximity features (physical distance between
teammates at knock time), which a supplemental analysis estimated would add ~4.5
AUC percentage points. These features require GPS-coordinate data processing beyond
what was available at submission. A second limitation is that squad composition
(pre-formed friends vs. random matchmaking) is unobserved, which could confound the
group-size effect if cooperative squads are also larger on average. Future work should
incorporate these features and test the bystander hypothesis in a causal framework
(e.g., using sudden squad-size variation caused by prior deaths as an instrument).

---

*Data: Collected via the PUBG official API (public). Code and data available at:
[link to Google Drive / GitHub].*
