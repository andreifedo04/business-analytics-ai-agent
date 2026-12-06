# Home Advantage in the 2025/26 Premier League — Independent Agent Analysis

**Revision note (6 December 2026):** The original autonomous choices and numerical results are preserved. Interpretive wording below is qualified in the active submission; the historical baseline is available in commit `5081cc8`.

**Research question:** "Is home advantage significant in the 2025/26 Premier League, and how is it reflected in match performance?"

**Agent model:** GLM-5.3-Flash (opencode) — this run was performed autonomously; no
external generative model was called for any statistic. All numbers below come from
deterministic scripts (seeds fixed) and are traceable to files in this directory:

- `results/autonomous/qc_summary.json` ← `src/autonomous/01_qc_data.py`
- `results/autonomous/analysis_results.json` (full statistical log incl. every test call) ← `src/autonomous/02_analysis_home_advantage.py`
- `results/autonomous/per_team_home_away.csv`, `performance_variables.csv`, `robustness_summary.csv`, `run_02_console.log` ← `src/autonomous/02_analysis_home_advantage.py`

This analysis was produced without consulting the pre-existing supervised scripts,
`plan.md`, `mistakes.md`, or `results/` outside `results/autonomous/`.

---

## 1. Data and quality control (script: `01_qc_data.py`)

- Read `data/raw/premier_league_2025_26.csv`: **380 match rows**, 132 columns
  (`qc_summary.json`).
- All 20 clubs present, each with exactly **19 home and 19 away games** → complete
  double round-robin; season spans 2025-08-15 to 2026-05-24.
- 0 unparsable dates (`%d/%m/%Y`), 0 duplicate fixtures, 0 missing values in any
  analysis column (goals, stats, average odds).
- Promoted clubs identified as Leeds, Burnley, Sunderland; "Big Six" defined as
  Arsenal, Chelsea, Liverpool, Man City, Man United, Tottenham (used only for a
  descriptive split).
- **Row accounting:** no rows were dropped at any stage of the main analysis;
  every filtered subsample below states its row count.
- Raw file integrity: MD5 `e7cf36c12c5d48d02c66516b36b3b417` verified unchanged
  after both scripts.

## 2. Methods chosen and why (script: `02_analysis_home_advantage.py`)

- **Primary endpoint (declared before testing):** match goal difference from the
  home perspective, `FTHG − FTAG`. Chosen as a numerical discrete goal difference, paired by
  design (each match yields both counts), and not dependent on the choice of point weights for wins/draws. The original rationale described it as continuous; goals are discrete.
- **Tests:** two-sided throughout, α = 0.05.
  - Match-level one-sample t-test **and** one-sample Wilcoxon on GD (the Wilcoxon
    guards against blowout-driven means). Bootstrap 95% CI (10,000 resamples,
    seed 202526) as a non-parametric complement.
  - Team-level paired tests (n = 20 clubs: home PPG vs own away PPG) — these
    change the unit of analysis but do not eliminate dependence because clubs share fixtures.
  - Paired Wilcoxon on goals within matches; Poisson GLM on long-format goals
    (760 rows = 2 per match) with the home indicator, using **cluster-robust SEs
    by team**; overdispersion diagnostic (Pearson χ²/df) plus a negative-binomial
    robustness fit.
  - Sign test for win probability among decisive matches; binomial comparison of
    the observed home-win share against the **de-vigged market-implied
    probability** (proportional method on AvgH/AvgD/AvgA) as a within-dataset market benchmark using an approximate common-probability binomial test.
  - Paired Wilcoxon + bootstrap CIs for six performance variables (secondary).
- **Assumptions flagged:** matches are approximately independent observations
  (mitigated by team-level paired tests and team-clustered SEs); Poisson mean =
  variance for the GLM (checked: dispersion 0.93, see §3); market odds assumed
  approximately efficient; no xG in this dataset, so performance proxies are
  shots-based. Multiple-comparison caveat: ~10 paired tests were run; the GD
  endpoint was primary and everything else should be read as secondary/descriptive.

## 3. Results

### 3.1 Headline: positive home association under the reported assumptions

All values from `analysis_results.json` (statlog) unless noted:

| Test | Result |
|---|---|
| **Primary:** one-sample t-test, mean GD vs 0 (n = 380) | mean **+0.303 goals** per match, 95% CI **[0.139, 0.466]**, t = 3.64, **p = 0.0003** |
| Primary robustness: one-sample Wilcoxon on GD | **p = 0.00014** |
| Bootstrap CI (10,000 resamples, seed 202526) | [0.139, 0.463] |
| Team-level paired t-test: home PPG vs own away PPG (n = 20) | 1.553 vs 1.174 PPG, diff **+0.379**, t = 4.09, **p = 0.0006** |
| Team-level paired Wilcoxon (n = 20) | p = 0.0016 |
| Paired Wilcoxon, home goals vs away goals (380 pairs) | 1.526 vs 1.224 goals, p = 0.00014 |
| Poisson GLM, goals ~ home, cluster-robust SEs by team (760 rows) | IRR = **1.247** (95% CI 1.106–1.407), p = 0.0003 — home teams score ~25% more goals |
| Overdispersion check | Pearson dispersion = 0.93 → no overdispersion; negative-binomial fit gives the same IRR (1.247, p = 0.0004) |
| Sign test, P(home win) = 0.5 among decisive matches (n = 276; 104 draws dropped) | home wins 162/276 = **58.7%**, p = 0.0046 |
| Overall result shares (380 matches) | home 42.6%, draw 27.4%, away 30.0% |

The effect is consistent across every method (parametric, rank-based,
resampling, count-model, and team-level): **~0.3 goals and ~0.38 points per
match to the home side.**

### 3.2 Market benchmark

De-vigged average implied probabilities: home 43.7%, draw 24.5%, away 31.8%
(`analysis_results.json`). Observed: 42.6% / 27.4% / 30.0%. Binomial test of the
home-win share vs the implied 43.7%: **p = 0.72** — the observed home advantage
does not differ significantly from the mean implied rate under the approximate test. This is not equivalence or evidence about previous seasons. Match-specific implied probabilities vary, so the ordinary binomial test is an approximation to a heterogeneous Bernoulli count; both approaches would require an independence assumption.

### 3.3 How it is reflected in match performance (`performance_variables.csv`)

| Variable | Home mean | Away mean | Diff | Wilcoxon p | Bootstrap 95% CI (diff) |
|---|---|---|---|---|---|
| Shots | 13.84 | 11.16 | **+2.68** | < 0.001 | [1.90, 3.46] |
| Shots on target | 4.50 | 3.87 | **+0.63** | 0.00017 | [0.30, 0.96] |
| Corners | 5.39 | 4.60 | **+0.79** | 0.00016 | [0.34, 1.24] |
| Fouls | 10.65 | 10.99 | −0.34 | 0.148 (ns) | [−0.77, 0.09] |
| Yellow cards | 1.67 | 2.08 | **−0.42** | < 0.001 | [−0.58, −0.25] |
| Red cards | 0.05 | 0.05 | −0.003 | 0.881 (ns) | [−0.03, 0.03] |

Home teams attack more (shots, shots on target, corners) and are **penalised
less** (~0.4 fewer yellow cards per match). The foul-count difference is not statistically significant; no fouls-adjusted model was fitted, so the card gap cannot be attributed to officiating or ruled out as a consequence of foul differences. Red cards are too
rare to say anything. Timing: half-time GD is already +0.195 (paired Wilcoxon
p = 0.0007), i.e. roughly **two-thirds of the eventual +0.303 GD is accrued by
half-time**.

### 3.4 Robustness checks (`robustness_summary.csv`)

| Check | n | Mean GD | p (t-test on GD) |
|---|---|---|---|
| First half of season | 190 | +0.347 | 0.0048 |
| Second half of season | 190 | +0.258 | 0.024 |
| Exclude matches involving promoted clubs (108 rows dropped) | 272 | +0.254 | 0.010 |
| Exclude blowouts (|GD| ≥ 4; 8 rows dropped) | 372 | +0.309 | < 0.0001 (Wilcoxon < 0.0001) |
| Big Six matches vs others (descriptive) | 198 / 182 | +0.237 vs +0.374 | — |

Every variant keeps the effect significant and of similar magnitude, so the
headline is not driven by blowouts, promoted clubs, or one half of the season.
At team level (`per_team_home_away.csv`), **15 of 20 clubs** had a better home
PPG than away PPG, 4 reversed it (Crystal Palace, Everton, Nott'm Forest,
Tottenham — Tottenham most strongly, −0.58 PPG), and 1 (Chelsea) was exactly
even. This descriptive count suggests the positive home association is not limited to two clubs; it does not establish independent club effects.

## 4. Interpretation (deliberately non-causal)

The data are **consistent with a positive home association in 2025/26 under the reported assumptions**, with a small standardised goal-difference effect in the supervised comparison: ~0.3 goals and ~0.38 points per match, home teams
winning 42.6% overall and 58.7% of decided matches. It shows up in attacking
output (more shots, shots on target, corners) and in card counts (fewer
yellows; no fouls-adjusted test was performed). I am not sure about mechanisms — the dataset cannot
separate crowd support, travel, familiarity, or officiating bias, and I make no
causal claim. I am also not sure whether the ~0.14-goal difference between the
Big Six and non-Big-Six splits means anything; no test was run on that split by
design (it is confounded with team strength).

**Limitations:** no xG (shots are cruder proxies); ~10 secondary tests imply
moderate multiple-comparison risk, mitigated by declaring GD primary in
advance; club identity makes matches non-independent (addressed via team-level
pairing and club-clustered SEs, but not eliminated, especially for opposing clubs in the same fixture); there are only 20 clusters. The market benchmark assumes odds calibration and uses a common-probability approximation. A single season cannot establish historical persistence.

## 5. Bottom line

The primary match-level test gives a positive goal difference (p = 0.0003 under its assumptions). The direction persists across the reported within-season robustness checks, some of which have larger p-values. The approximate market comparison fails to reject the implied home-win rate (p = 0.72). Home teams recorded more attacking activity and fewer yellow cards. These findings are associational, not causal or evidence of cross-season persistence.
