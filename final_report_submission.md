# Home Advantage in the 2025/26 Premier League — A Business Analytics AI Project Report

**Author:** Andrei Fedorov  
**Date:** 16 November 2026  
**Project:** A supervised and an autonomous AI analysis of home advantage in the 2025/26 Premier League, with an independent verification audit

## Abstract

This report examines whether home advantage remained statistically significant in the 2025/26 English Premier League and how it is reflected in match performance. Two separately specified analyses of the same read-only dataset were conducted: a supervised pipeline executed against an approved research plan, and an autonomous AI agent run that chose its own methodology. Both reach the same headline result — home teams scored **+0.303 goals per match more than away teams** (two-sided p = 0.000308), a statistically significant but **small** effect (Cohen's d ≈ 0.19, 95% CI for the mean difference [0.140, 0.466]) — and the autonomous run adds robustness evidence from team-level, count-model, bootstrap and market-benchmark specifications. The project documents **seven confirmed AI errors** (all in labels, counts, checks or process; none changed a test statistic, p-value, point estimate or the direction of any conclusion), separates them from methodological concerns and from limitations, and distinguishes the author's independent recomputation of the headline mean from the AI's verification of the remaining statistics. A new independent recomputation, using hand-coded statistical formulae with no scipy or statsmodels calls, reproduces 45 of the 47 checked quantities directly; the remaining two are reconciled by applying the documented small-sample correction for cluster-robust standard errors, which reproduces the stored values. Because both original analyses used the same dataset, the same model (GLM-5.3-Flash Free), the same libraries and the same AI-assisted workflow, their agreement is treated throughout as **consistency evidence, not proof of accuracy**.

*Provenance statement:* every numerical result in this report is traceable to a file in `results/` and to the script that produced it; the mapping appears in Appendix A. AI verification runs performed on 16 November 2026 are in `results/verification/` and are attributed to the AI assistant, not to the author; the author's own Terminal checks, including the recomputation of the headline mean, are documented in §3.1. Model and session provenance for each phase is recorded in §3.4.

---

# 1. Analysis (50%)

## 1.1 Research question and hypothesis

**Research question** (as approved in `plan.md`):

> Is home advantage still significant in the 2025/26 Premier League, and how is it reflected in match performance?

**Hypothesis:** home teams score more goals and have more shots on target than away teams. Home advantage is itself a long-documented phenomenon in association football (Pollard, 2008).

**Design caveat, declared in advance:** this is an observational analysis of one season's fixtures. Any difference found is an *association*; nothing in the design supports the claim that *playing at home causes* better performance. No causal claims are made anywhere in this report.

## 1.2 Dataset and data integrity

| Property | Value | Source |
|---|---|---|
| File | `data/raw/premier_league_2025_26.csv` | `data/README.md` |
| Matches | 380 | `data/README.md`; author check (§3.1) |
| Columns | 132 | independent `csv.reader` check (§3.2); see §2.1, error 5 |
| Teams | 20 (each with exactly 19 home and 19 away games) | `results/autonomous/qc_summary.json` ← `src/autonomous/01_qc_data.py` |
| Season span | 15 Aug 2025 – 24 May 2026, complete double round-robin | `data/README.md`; `results/autonomous/qc_summary.json` |
| Source | football-data.co.uk, division E0 (Football-Data.co.uk, 2026) | `data/README.md` |

The file has a UTF-8 BOM (read with `encoding="utf-8-sig"`) and dd/mm/yyyy dates. All match-metadata, result, half-time-result, match-statistics and referee columns are complete (0 missing values); only some bookmaker odds columns have structural missingness (`data/README.md`). In addition, `FTR` is consistent with the sign of `FTHG − FTAG` in **all 380 rows** (0 mismatches; `results/verification/awk_checks.txt` §4, run 16 November 2026). The raw file was never modified (AGENTS.md rule 1): its MD5 (`e7cf36c12c5d48d02c66516b36b3b417`) was recorded before the autonomous QC step and verified unchanged after both autonomous scripts ran (`results/autonomous/qc_summary.json` ← `src/autonomous/01_qc_data.py`; `results/autonomous/analysis_results.json` ← `src/autonomous/02_analysis_home_advantage.py`).

An earlier version of the autonomous QC summary reported the column count as 133; that was a provenance error (the count was taken after a derived column had been added), corrected and documented in §2.1 (error 5). The correct count of the original CSV is **132**.

The supervised analysis worked from a 7-column analysis table (`HomeTeam`, `AwayTeam`, `FTHG`, `FTAG`, `FTR`, `HST`, `AST`), persisted to `data/derived/matches_core.csv` ← `src/analysis_home_advantage.py`. The autonomous analysis additionally used half-time goals, all six match-statistics pairs, and the **opening** market-average 1X2 odds (`AvgH`/`AvgD`/`AvgA`; `data/README.md` Group 6). It did not use the closing-odds aggregates.

## 1.3 Statistical methodology — supervised pipeline

The supervised pipeline (`src/analysis_home_advantage.py`, executing version 2 of `plan.md`) was structured in four parts: descriptives, hypothesis tests, a sensitivity check, and visualisations.

**Primary test — paired t-test on goal differences.** For each match, the paired difference d = FTHG − FTAG was tested against zero (H₀: mean difference = 0). Pairing is structurally correct: each match contributes one home and one away observation under identical conditions. Reported: t statistic, two-sided and one-sided p-values, two-sided 95% CI for the mean difference, and Cohen's d (paired; Cohen, 1988). The same battery was applied to shots on target (HST − AST), a second endpoint specified in the approved plan rather than an exploratory addition.

**Multiplicity across the two endpoints.** Two directional tests were pre-specified (goals, shots on target). Both are reported with two-sided p-values and both remain significant at a Bonferroni-adjusted α = 0.025 by a wide margin (0.000308 and 0.000214). No adjustment was needed to preserve either conclusion; the point is stated so that the two tests are not presented as a single confirmatory result.

**Stated assumptions** (AGENTS.md rule 7):
- *Independence of matches* — a **known limitation**: the same 20 clubs appear in ~38 matches each, so observations share team-level factors and standard errors may be somewhat optimistic. The supervised analysis flagged this in its output notes but did not model it; §1.4 and §3.3 describe how far the autonomous run's team-level and clustered specifications mitigate it.
- *Approximate normality of differences* — goals are small discrete integers, so exact normality is doubtful; with n = 380 the t-test is robust to moderate non-normality by the central limit theorem. The histogram in Figure 3 is **descriptive**; it is not a test of the sampling distribution's normality. The Wilcoxon companion and the bootstrap interval are the substantive checks on this assumption.
- *No missing values* in analysed columns — asserted before testing.

**Companion robustness test — Wilcoxon signed-rank (Wilcoxon, 1945)** on the same paired differences. Zero differences are dropped by scipy's default (`zero_method="wilcox"`): 104 goal differences (all drawn matches) and 43 shots-on-target differences. The test therefore applies to the distribution of *non-zero* differences, and its null is symmetry of that distribution about zero — a slightly different estimand from the t-test's mean. Mild additional assumption: symmetry under H₀.

**Secondary check — exact binomial test** on decided matches (draws excluded): H₀: P(home win) = 0.5. This directly tests whether home teams win more often than away teams, and replaced a proposed chi-square goodness-of-fit test that was removed before implementation (§2.2).

**Sensitivity analysis:** the primary tests were re-run excluding the 5 matches with the largest |goal difference| (ties broken deterministically by home then away team name; the five excluded matches, |GD| = 5, 5, 4, 4, 4, are listed in `results/sensitivity_excluded_matches.csv` ← `src/analysis_home_advantage.py`).

**Sidedness and CI conventions (explicit).** All 95% confidence intervals are two-sided; one-sided p-values are reported only for the directional hypothesis tests and are labelled as such. Goal-difference and shots-on-target CIs use the normal approximation (mean ± 1.96 × SE); the win-proportion CI is the two-sided exact Clopper–Pearson interval (Clopper & Pearson, 1934). The supervised run treated the one-sided p-value as its primary reported quantity — defensible for a directional hypothesis, but a convention that matters for cross-run comparison (§1.5.5, §3.3).

## 1.4 Statistical methodology — autonomous extension

The autonomous run (`src/autonomous/01_qc_data.py`, `src/autonomous/02_analysis_home_advantage.py`; findings in `results/autonomous/findings.md`) states that it worked without reading `plan.md`, `mistakes.md`, or `results/` outside its own directory, and made its own methodological decisions:

- **Declared primary endpoint in advance:** match goal difference (FTHG − FTAG, home perspective), with all other endpoints marked secondary/descriptive and an explicit multiple-testing caveat (~10 paired tests were run).
- **Two-sided tests throughout** (α = 0.05).
- **Team-level paired tests (n = 20 clubs):** each club's home points-per-game against its own away points-per-game. This changes the unit of analysis from matches to clubs and gives every club equal weight. It is a **re-weighting of the same 380 match results, not an independent sample**: each match enters one club's home record and another club's away record. It therefore addresses one aspect of team-level dependence (unequal numbers of matches per club, and match-level weighting) but does not create independent observations (§3.3).
- **Poisson GLM on long-format goals** (760 team-match rows) with a home indicator and **cluster-robust standard errors grouped by club** (White, 1980; Cameron & Miller, 2015), preceded by a Pearson dispersion diagnostic (0.929 → no overdispersion) and followed by a negative-binomial robustness fit. With no covariates the model is a reparameterisation of the ratio of mean goals (1.5263 / 1.2237 = 1.247), so it corroborates the descriptive means rather than adding an independent line of evidence. Twenty clusters is at the low end for cluster-robust asymptotics (§1.8).
- **Percentile bootstrap CI** for the mean goal difference (10,000 resamples, seed 202526; Efron, 1979). This re-expresses the same mean with a different interval construction; it is a check on the interval method, not separate evidence about the effect.
- **Market benchmark:** de-vigged (proportional method) implied probabilities from the **opening** average odds (`AvgH`/`AvgD`/`AvgA`), compared with the observed home-win share — the only piece of *external* information in either run. It benchmarks the win *rate*, not the goal-difference magnitude.
- **Six performance variables** (shots, shots on target, fouls, corners, yellow cards, red cards) tested with paired Wilcoxon plus bootstrap CIs; a half-time goal-difference comparison for timing.
- **Robustness checks:** first vs second half of the season (split at the chronological midpoint, 190/190), exclusion of matches involving promoted clubs (n = 272), exclusion of blowouts (|GD| ≥ 4, n = 372), a descriptive Big Six vs rest split (deliberately not significance-tested, as the split is confounded with team strength), and a count of clubs whose home PPG exceeds their away PPG.
- **Data QC:** date parsing, per-club 19/19 home/away balance, missingness across 20 key columns, duplicate-fixture check, and MD5 integrity hashing of the raw file before and after analysis.

## 1.5 Findings

### 1.5.1 Descriptive results

Outcome shares over 380 matches (`results/outcome_counts.csv` ← `src/analysis_home_advantage.py` Part 1; identical values in `results/autonomous/analysis_results.json` ← `src/autonomous/02_analysis_home_advantage.py`):

| Outcome | Count | Share |
|---|---|---|
| Home win (H) | 162 | 42.63% |
| Draw (D) | 104 | 27.37% |
| Away win (A) | 114 | 30.00% |

Averages (n = 380; all CIs two-sided):

| Quantity | Value | Source file |
|---|---|---|
| Mean home goals (FTHG) | 1.5263 | `results/goals_summary.csv` |
| Mean away goals (FTAG) | 1.2237 | `results/goals_summary.csv` |
| Mean goal difference | **+0.3026** | `results/goals_summary.csv` |
| SD of per-match goal difference | 1.6196 | `results/verification/independent_verification.json` |
| 95% CI for mean GD | [0.1398, 0.4655] | `results/goals_summary.csv` |
| Mean home shots on target | 4.5026 | `results/sots_summary.csv`; `results/autonomous/performance_variables.csv` |
| Mean away shots on target | 3.8711 | `results/sots_summary.csv`; `results/autonomous/performance_variables.csv` |
| Mean SOT difference | +0.6316, 95% CI [0.3004, 0.9628] | `results/sots_summary.csv`; `results/test_results.csv` |

The SD is reported so that Cohen's d can be reconstructed: d = 0.3026 / 1.6196 = 0.1869.

### 1.5.2 Hypothesis tests

All values from `results/test_results.csv` ← `src/analysis_home_advantage.py` Part 2 unless noted (see the notes below for the two-sided Wilcoxon statistic, which that file does not store). Two-sided p-values are shown as the comparable quantities (the supervised run's one-sided values in parentheses); see §3.3 for why this alignment matters.

| Test | Statistic | p (two-sided) | Effect size | 95% CI (two-sided) |
|---|---|---|---|---|
| Paired t-test, GD (n = 380) — *primary* | t = 3.6424 | **0.000308** (one-sided: 0.000154) | Cohen's d = 0.1869 — **small** | [0.1398, 0.4655] |
| Wilcoxon signed-rank, GD (104 zeros dropped) | W = 14175 | **0.000145** (one-sided: 7.2×10⁻⁵) | — | — |
| Paired t-test, SOT (n = 380) — *second pre-specified endpoint* | t = 3.7376 | **0.000214** (one-sided: 0.000107) | Cohen's d = 0.1917 — **small** | [0.3004, 0.9628] |
| Wilcoxon signed-rank, SOT (43 zeros dropped) | W = 21770 | **0.000167** (one-sided: 8.3×10⁻⁵) | — | — |
| Exact binomial, home wins among 276 decided matches | k = 162 | **0.004581** (one-sided: 0.00229) | 58.70% home win share | **[0.5264, 0.6456]** (Clopper–Pearson exact, corrected — §2.1, error 2) |

*Notes on the table.* (i) The Wilcoxon rows report the **two-sided** statistic, min(T⁺, T⁻). scipy returns T⁺ instead when `alternative="greater"` (T⁺ = 24051 for goals, 35183 for shots on target), which is what the supervised script requested for its one-sided test; the `statistic` column of `results/test_results.csv` therefore stores T⁺, while the two-sided values (14175, 21770) are in `results/autonomous/analysis_results.json` and `results/verification/independent_verification.json`. The one-sided statistic must not be presented next to a two-sided p-value; doing so was error 7 (§2.1). (ii) Cohen's d belongs to the paired t-test; it is not an effect size for the Wilcoxon test, and the CI shown is for the mean difference. (iii) The Wilcoxon p-values agree with a hand-coded normal approximation to within 10⁻⁶ (§3.3).

Every test in the table rejects its null at α = 0.05. The effect size is, however, **small**: Cohen's d ≈ 0.19 lies just below Cohen's conventional 0.2 threshold. The plain-language reading is that home advantage in 2025/26 was statistically detectable but modest in practical magnitude — roughly a third of a goal per match, not a dominant effect.

### 1.5.3 Autonomous-run results

*Source: `results/autonomous/analysis_results.json` ← `src/autonomous/02_analysis_home_advantage.py`.*

- **Core agreement:** one-sample t-test on GD gives t = 3.6424, two-sided p = 0.000308, mean +0.3026, t-based 95% CI [0.1393, 0.4660]; the bootstrap CI (10,000 resamples) is [0.1395, 0.4632]; the one-sample Wilcoxon gives p = 0.000145 with statistic 14175. These are the same computations as the supervised ones (a paired t-test on two columns is a one-sample t-test on their difference), not independent replications.
- **Team-level tests (n = 20 clubs):** mean home PPG 1.5526 vs away PPG 1.1737, difference +0.379 points per match; paired t-test t = 4.087, p = 0.000628; paired Wilcoxon p = 0.00158 (19 informative pairs after Chelsea's exactly even home/away record is dropped by the default zero handling).
- **Poisson GLM** (goals ~ home indicator, 760 rows, cluster-robust SEs by club): incidence-rate ratio **1.247** (95% CI 1.106–1.407, p = 0.000319) — home teams scored roughly 25% more goals per match. The stored SE (0.0614) is the small-sample-corrected cluster-robust value; without the correction the same estimator gives 0.0598 (p = 0.00022), so the choice of variant affects the third significant figure only. The negative-binomial fit agrees (IRR 1.247, p = 0.000385) after the dispersion diagnostic showed no overdispersion (0.929). With 20 clusters, cluster-robust inference is at the low end of what is reliable (§1.8).
- **Market benchmark:** de-vigged implied shares were home 43.68%, draw 24.54%, away 31.78%, against observed 42.63% / 27.37% / 30.00%. A binomial test of the observed home-win share against the implied 43.68% gives **p = 0.717**: the observed home-win rate is not significantly different from the rate implied by the opening odds. This is a failure to reject, not a demonstration of equivalence, and it concerns the win rate only. (The test assumes odds efficiency and treats matches as independent Bernoulli trials; the de-vig method was not sensitivity-checked — §1.8.)
- **Performance variables** (`results/autonomous/performance_variables.csv`): home teams took more shots (+2.68, Wilcoxon p < 10⁻¹⁰), more shots on target (+0.63, p = 0.000167), and more corners (+0.79, p = 0.000158); committed slightly fewer fouls (−0.34, p = 0.148, not significant); received ~0.42 fewer yellow cards (p < 10⁻⁵); red cards were too rare to interpret (p = 0.881). Half-time goal difference was already +0.195 (p = 0.000717), i.e. roughly two-thirds of the full-time +0.303 had accrued by the interval — a descriptive timing statement, not a causal decomposition.
- **Robustness checks** (`results/autonomous/robustness_summary.csv`): first half of season +0.347 (p = 0.0048); second half +0.258 (p = 0.0242); excluding promoted-club matches (n = 272) +0.254 (p = 0.0102); excluding blowouts |GD| ≥ 4 (n = 372) +0.309 (p < 0.0001); **15 of 20 clubs** had a better home PPG than away PPG, 4 reversed the pattern and 1 (Chelsea) was exactly even (`results/autonomous/per_team_home_away.csv`). The Big Six/rest split (+0.237, n = 198, vs +0.374, n = 182) is descriptive only and was deliberately not tested.

### 1.5.4 Sensitivity analysis (supervised)

Excluding the 5 largest |goal difference| matches (n = 375): mean difference +0.2960, CI [0.1392, 0.4528], t = 3.6989, two-sided p = 0.000249, d = 0.191 (`results/sensitivity_summary.csv` ← `src/analysis_home_advantage.py` Part 3). The CI still excludes zero and the direction is unchanged, so the conclusion does not depend on a handful of extreme results.

### 1.5.5 Cross-run consistency — and what it does and does not show

Once sidedness conventions are aligned (§3.3), the two runs agree on every shared quantity: means, t statistics, two-sided p-values, and CIs overlapping within ~0.001 goals (full table in `results/analysis_comparison.md`). This consistency is meaningful but limited: both analyses used the same 380-row dataset, the same model (GLM-5.3-Flash Free), the same statistical libraries (scipy, statsmodels, pandas), and were produced within the same AI-assisted workflow. A data error, a mis-specified variable or a subtly wrong column mapping would replicate across both runs. Agreement is therefore treated as *consistency evidence*, not validation. What is genuinely independent of the two scripts is: the author's shell checks (§3.1), which include a recomputation of the headline mean goal difference, the market benchmark's external odds data, the previously undocumented cross-checks added on 16 November 2026 (§3.2), and the fact that the two runs used different scipy and statsmodels versions yet produced identical core statistics.

## 1.6 Visualisations

Four charts were produced by `src/analysis_home_advantage.py` Part 4 and are reproduced below. They illustrate the numbers above and add none of their own; each caption names the file supplying its values.

![Figure 1](results/chart1_outcome_counts.png)

**Figure 1 — Match outcomes, 2025/26 (n = 380).** Home wins 162 (42.6%), draws 104 (27.4%), away wins 114 (30.0%). Values: `results/outcome_counts.csv`.

![Figure 2](results/chart2_means_goals_sot.png)

**Figure 2 — Mean goals and mean shots on target per match, home vs away (n = 380).** Goals 1.53 vs 1.22; shots on target 4.50 vs 3.87. Values: `results/goals_summary.csv`, `results/sots_summary.csv`.

![Figure 3](results/chart3_goal_diff_histogram.png)

**Figure 3 — Distribution of per-match goal difference (FTHG − FTAG, n = 380).** The dashed line marks zero; the red line marks the mean (+0.30). The distribution is discrete, bounded and mildly left-skewed. It is shown for orientation; the t-test's validity rests on the central limit theorem at n = 380 and on the agreement of the Wilcoxon and bootstrap results, not on this histogram. Values: `results/goals_summary.csv`.

![Figure 4](results/chart4_sot_boxplots.png)

**Figure 4 — Shots on target by team role (n = 380 matches each).** Boxes show median and interquartile range, whiskers 1.5 × IQR, circles outliers. Home median 4, away median 4; the means differ (4.50 vs 3.87) even though the medians do not, which is why the paired tests rather than a median comparison carry the inference. Values: `results/sots_summary.csv`, `results/autonomous/performance_variables.csv`.

## 1.7 Interpretation

The evidence is consistent with a **statistically significant but small home advantage in the 2025/26 Premier League**: approximately +0.30 goals and +0.38 points per match to the home side, a 42.6% overall home-win share and 58.7% of the 276 decided matches, and home teams scoring ~25% more goals than away teams. The effect appears in both halves of the season, survives excluding extreme scorelines, promoted-club matches and blowouts, holds for 15 of 20 clubs, and is not significantly different from the home-win rate implied by the opening betting odds.

It manifested in attacking output (more shots, shots on target, corners) and in the card record (fewer yellow cards at a similar foul count). The card observation invites a refereeing interpretation, but the dataset cannot test it — no fouls-adjusted card model was run and none is claimed. What the data cannot do is separate mechanisms: crowd support, travel, familiarity and officiating are all confounded in the home/away designation, and no claim is made about which drives the effect. I am similarly not sure whether the ~0.14-goal gap between the Big Six and non-Big-Six splits means anything — no test was run on that split by design, because club group is confounded with team strength.

## 1.8 Limitations (analysis-level)

- **Independence/clustering:** matches share clubs. Partially mitigated by the team-level pairing (a re-weighting) and by cluster-robust standard errors; neither eliminates it. With only **20 clusters**, cluster-robust standard errors can be downward-biased, so the GLM p-values should be treated as approximate (a wild-cluster bootstrap would be the appropriate check).
- **Single season:** one 380-match season; no cross-season comparison is possible from these data, and the estimate is an average over one particular fixture set.
- **No xG:** performance proxies are shot-based counts, cruder than expected-goals measures.
- **Small effect size:** with d ≈ 0.19, the practical significance of the advantage is modest even though it is statistically unambiguous.
- **Odds data:** the market benchmark relies on `Avg*` opening aggregates whose exact bookmaker composition is not specified in the official key (`data/README.md`), assumes odds efficiency, uses one de-vig method, and compares the observed count against 380 × the mean implied probability rather than against the sum of match-specific probabilities (a Poisson-binomial comparison). The binomial version is conservative, but it is an approximation.
- **Multiple testing:** ~10 secondary tests were run in the autonomous analysis; the declared primary endpoint mitigates but does not remove the multiplicity concern.
- **Dependence between the evidence lines:** the t-test, Wilcoxon companion, bootstrap, Poisson GLM and team-level test all estimate the same 380 match outcomes. They are robustness checks on method and weighting, not independent replications.

---

# 2. Reflection (30%)

Three categories are kept separate throughout this section: **confirmed errors** (things that were wrong and were corrected, §2.1), **methodological concerns** (defensible-looking choices that were questioned, §2.2), and **limitations** (properties of the design or data that remain true, §1.8 and §3.5).

## 2.1 Confirmed AI errors

Seven errors were confirmed over the course of the project. They are documented in `mistakes.md` (supervised run and this report) and `results/autonomous/agent_mistakes.md` (autonomous run). One pattern runs through them: **none changed a test statistic, p-value, mean or the direction of any conclusion**. What they changed was labels, counts, a safety check, a description string, the execution environment and one explanatory claim. Two errors affected a reported statistical quantity — a confidence interval that was wrong for its stated interpretation (error 2) and a one-sided statistic printed beside a two-sided p-value (error 7) — and in both cases the correction leaves every conclusion untouched.

| # | Error | Type | Cause | How identified | Correction | Source |
|---|---|---|---|---|---|---|
| 1 | Plan stated the analysis needed **6** columns but listed **7** | Documentation | Careless enumeration in generated prose | The author counted the listed names against the stated total | Column list corrected to 7; code now asserts `len(KEEP) == 7` | `mistakes.md`, Issue 1 |
| 2 | Binomial 95% CI reported as **[0.5359, 1.0000]** and labelled *two-sided*, when it was a **one-sided** lower-bound interval. Correct two-sided exact (Clopper–Pearson) interval: **[0.5264, 0.6456]** | Statistical labelling | `binomtest(...).proportion_ci()` inherits the **sidedness of the test object**; the interval came from a one-sided (`alternative="greater"`) object while the label said two-sided | Identified during an **external review of the AI output** (not by the agent, and not by the author's own calculation); OpenCode then recomputed both variants explicitly | Script builds the two-sided CI from a two-sided `binomtest` object, reports the one-sided interval separately labelled "(lower bound only)"; `results/test_results.csv` regenerated. p-values unaffected (0.00229 one-sided, 0.004581 two-sided); corrected interval still excludes 0.5 | `mistakes.md`, CI entry (attribution corrected 15 November 2026) |
| 3 | Autonomous integrity check read `assert raw_hash_after == raw_hash_after` — comparing a value with itself, a tautology that would pass even if the raw file had been modified | Safety check | Logic error: the before-analysis hash was never actually compared | Self-identified during the autonomous run and logged by the agent | Check rewritten to load the before-analysis MD5 from `results/autonomous/qc_summary.json` and assert equality; re-run passes and matches the QC hash | `results/autonomous/agent_mistakes.md`, #1 |
| 4 | Log string referred to `ppg_diff` as `ppe_diff` | Cosmetic | Typo in a description string | Self-identified; logged by the agent | Corrected; no numeric output affected | `results/autonomous/agent_mistakes.md`, #2 |
| 5 | `results/autonomous/qc_summary.json` reported `"n_columns": 133` as the raw file's column count; the true count is **132** | Metadata/provenance | The QC script captured `df.shape[1]` **after** adding the derived `DateParsed` column, then labelled it a property of the file | Found during the supervised-vs-autonomous comparison; independently verified with `csv.reader` (132 fields in the header and in all 380 data rows) and a read-only pandas load (132 on load, 133 after the derived column) | Script records `n_columns_raw` (132) and `n_columns_incl_derived` (133) separately; QC summary regenerated (QC script only; no statistical analysis re-run) | `results/autonomous/agent_mistakes.md`, #3; `results/analysis_comparison.md` §4 |
| 6 | The supervised analysis ran in the declared project environment, but the autonomous scripts ran under bare `python3` → **Anaconda system interpreter** (`/opt/anaconda3/bin/python3`, scipy 1.16.3, statsmodels 0.14.6), not the declared environment (scipy 1.18.1, statsmodels 0.15.0) | Process / reproducibility | The autonomous run invoked `python3` without the project's environment manager; nothing in the outputs records the interpreter | Identified during the cross-run comparison by inspecting the cached execution-log command lines | Documented; **not yet remediated** — `scipy` is still undeclared and the scripts do not log their interpreter. No numeric discrepancy resulted | `results/autonomous/agent_mistakes.md`, #4 |
| 7 | An earlier draft of this report explained the different Wilcoxon statistics (24051 vs 14175) as a *scipy version/reporting convention*, and printed a one-sided statistic beside a two-sided p | Documentation / sidedness | Plausible but unchecked explanation of a numerical difference; the statistic came from the `alternative="greater"` call, the p from the two-sided call | Found during the independent review of the draft (16 November 2026) by recomputing the rank sums and re-running both `alternative` settings on scipy 1.18.1 | This report gives the two-sided statistic (14175 goals, 21770 SOT), labels T⁺ where the one-sided statistic is meant, and corrects the explanation. No stored result modified | `mistakes.md`, Wilcoxon entry; `results/verification/independent_verification.md` |

Two entries deserve comment. Errors 2 and 7 share a root cause: in both cases the code or the prose **trusted what a library call or a number appeared to mean without checking what it actually inherited or compared**. A confidence interval silently inherited the sidedness of its parent test object; a statistic silently inherited the `alternative` argument of a different call; an assertion silently compared a value with itself.

**Evidence quality of this table.** Errors 1 and 2 were found by human scrutiny (the author for 1; an external reviewer for 2). Errors 3–6 rest on the **agent's own log plus the current, post-fix state of the code**: the project has no version-control history, so no one can inspect the buggy versions directly. Error 7 was found by AI review of the draft. This asymmetry is reported rather than smoothed over: "confirmed" here means "documented and corrected", not "independently witnessed by a human".

## 2.2 Methodological concerns (distinct from confirmed errors)

These were not calculation errors. Each was a defensible-looking choice that was identified as questionable and addressed — mostly before any code was written.

- **Chi-square goodness-of-fit against equal thirds** (proposed in plan v1). Mathematically valid, assumptions met — but its null ("home wins, draws and away wins each occur one-third of the time") does not test home *superiority*: a significant result could be driven entirely by the draw rate, with home and away shares exactly equal. Removed and replaced, for the win-share claim, by the exact binomial test on decided matches (`mistakes.md`, Issue 2).
- **One-sided vs two-sided primary convention.** The supervised plan reported one-sided p-values as primary (defensible for a directional hypothesis); the autonomous run chose two-sided throughout. The comparison uses two-sided values throughout. Neither choice is an error, but mixing them would manufacture a factor-of-two discrepancy.
- **Normal-approximation CIs** (mean ± 1.96 × SE) rather than exact t-based intervals in the supervised run — negligible at n = 380 (t-based and bootstrap intervals agree within ~0.001 goals), but a choice worth stating.
- **Silent Wilcoxon zero handling.** Both runs used scipy's default, which drops zero differences: 104 goal differences (the draws) and, at team level, Chelsea's exactly even home/away PPG (leaving 19 informative pairs). Neither run documented this at the time. It changes the estimand to the distribution of non-zero differences, and it is now stated explicitly (§1.3).
- **De-vig method.** The market benchmark used proportional de-vigging of average odds, one of several standard methods, without sensitivity analysis; the odds-efficiency assumption is stated but untested.
- **Big Six split.** Presented descriptively by the autonomous run and correctly *not* significance-tested, because club group is confounded with team strength — but its presentation still invites an unconfounded reading.
- **Refereeing interpretation of the card gap.** "Fewer yellows at constant fouls" is one interpretive step beyond what was tested; it is flagged as a hypothesis, not a finding.
- **Redundant negative-binomial fit.** Kept as a robustness formality after the dispersion diagnostic (0.929) already showed no overdispersion.
- **Two interpretive overstatements, corrected.** (i) The Poisson IRR, the bootstrap interval and the team-level test were presented as *converging independent evidence*; they are re-expressions or re-weightings of the same 380 match results (§1.4, §1.8). (ii) The report described the team-level test as *directly addressing* the dependence limitation; it changes the unit of analysis but does not create independent observations (§3.3). Neither correction changes any number.

## 2.3 Dependencies and the Python environment discrepancy

`pyproject.toml` declares `pandas`, `matplotlib` and `statsmodels` (>= 0.15.0). **`scipy` is used directly by both analysis scripts but is not declared** — it is present only as a transitive dependency. This is a genuine reproducibility gap.

Inspection of the cached execution logs (recorded command lines; documented in `results/autonomous/agent_mistakes.md`, #4) established that the two runs were executed in **different environments**:

| Run | Command used | Interpreter | Library versions |
|---|---|---|---|
| Supervised (`src/analysis_home_advantage.py`) | `uv run python …` | Project venv (declared in `pyproject.toml`) | scipy 1.18.1, statsmodels 0.15.0 |
| Autonomous (`src/autonomous/01_qc_data.py`, `src/autonomous/02_analysis_home_advantage.py`) | bare `python3 …` | **Anaconda system interpreter** (`/opt/anaconda3/bin/python3`) | scipy 1.16.3, statsmodels 0.14.6 |

The autonomous results were therefore produced **outside the declared project environment**, and its statsmodels version (0.14.6) also falls below the `>= 0.15.0` floor declared in `pyproject.toml`. No numerical discrepancy resulted — the shared core statistics are identical across the two scipy versions — but the risk is real: library defaults (for example, Wilcoxon zero handling) or numerics can change between versions, nothing in the output files records which environment produced them, and "rerunning the same analysis" would silently depend on which interpreter the caller invokes. This is logged as error 6 in §2.1 rather than as a mere caveat, because it is a process failure by the agent, not an unavoidable property of the data.

Recommended remediation (documented, not yet applied): add `scipy` to `pyproject.toml`, run all project scripts via `uv run`, and log interpreter and library versions in each run's console output.

## 2.4 How the supervised and autonomous runs differed — including in how they failed

**Methodological differences (substantive):**
- The supervised run followed an approved plan line-by-line, including its sensitivity check and sidedness conventions; the autonomous run chose its own endpoint, tests and robustness set. Several of its additions — betting odds, team-level clustered inference, half-season splits — are explicitly listed as *out of scope* in `plan.md`. They are best read as a separate, deliberately unconstrained second analysis, run in a fresh session on the same model, not as amendments to the approved plan; the plan itself was never updated.
- The autonomous run **modelled** the dependence problem (team-level pairing, clustered SEs) that the supervised run could only *flag* as a limitation. That is the most valuable methodological difference — with the qualification that it changes weights and standard errors rather than creating independent data (§3.3).
- The autonomous run added the market benchmark, the only external reference point in the project; the supervised run's distinctive contributions were the plan-driven sensitivity exclusion and the sidedness bookkeeping.

**Failure-mode differences:** the supervised run's confirmed errors were at the *plan and labelling* level (the enumeration error, the CI mislabel) and were caught by human scrutiny of its output. The autonomous run's confirmed errors were at the *self-check and process* level — a safety assertion that was itself broken, and an execution environment that bypassed the declared dependencies — meaning its own integrity mechanism needed the same scrutiny it applied to the data. Neither run produced a wrong statistic; both produced wrong metadata, labels or process, which is precisely the class of error that numerical agreement checks do not catch. A third failure mode appeared in the report itself: a plausible explanation of a numerical difference that was never checked (error 7).

**What the autonomous agent decided alone:** the primary endpoint, the two-sided convention, the team-level and clustered designs, the bootstrap parameters, the market benchmark, the six secondary variables, the robustness set, the definitions of promoted clubs and the Big Six (injected from its own football knowledge — external facts, not dataset facts), the decision *not* to test the Big Six split, and the MD5 integrity protocol.

## 2.5 Lessons learned for future AI use

1. **Make every self-description machine-checkable.** The "6 columns vs a 7-item list" error would have been impossible with `assert len(cols) == len(names)` in place — which is the fix adopted.
2. **Never trust a library label; verify the object it came from.** The CI bug arose because `proportion_ci()` inherits sidedness from its parent test object. Interval endpoints should be recomputed from an object whose `alternative` matches the interval being reported.
3. **Verify the explanation, not just the number.** Error 7 shows that a tidy causal story ("the library changed its convention") can be as wrong as a calculation — and harder to notice, because the number was right. Recompute under both settings before attributing a difference to a toolchain.
4. **Safety checks need safety checks.** A tautological assertion passes silently; an integrity check comparing a hash with itself is worse than no check, because it *creates* false confidence. Compare against an independently stored value.
5. **Capture provenance at the right moment.** The 133-column error came from recording metadata after mutating the DataFrame. Record file-level facts before deriving anything.
6. **Pin the environment, and let the output say so.** Running a second analysis under a different interpreter than the one declared is invisible unless someone reads the logs. Declare every directly used library and record the interpreter and versions in the run's own output.
7. **A second AI run adds most value where the first was weakest.** The autonomous run did not correct any statistic, but it exposed a design gap (dependence handling) and, through comparison, one metadata bug and one process failure.
8. **Human verification and AI verification catch different things.** The author caught a plan-level enumeration error and independently reproduced the headline mean from the raw file; an external reviewer caught a mislabelled interval; the AI caught its own tautology and the column-count bug; an AI review of the draft caught a wrong explanation. None of these was caught by the agent's confidence, and none by numerical agreement alone.
9. **Agreement is not accuracy.** Two AI runs sharing a model, a dataset, a toolchain and a workflow will share their blind spots (§1.5.5, §3.3).

## 2.6 Relation to course themes: AI-agent reliability and statistical verification

The audit trail in this report speaks to two themes in the course readings. On AI-agent reliability, the failure modes documented in §2.1 are not arithmetic errors but specification, verification and process failures of the kind catalogued by Amodei et al. (2016): a check that checked nothing, an environment that silently differed from the declared one, and a plausible but unverified explanation. The accountability framework of Raji et al. (2020) — documented decisions, preserved evidence, and explicit disclosure of what was and was not audited — is the model this report follows, and the dependency and environment concerns of Sculley et al. (2015) appear concretely as error 6. On statistical verification, the report relies on the classical procedures it cites — exact binomial intervals (Clopper & Pearson, 1934), rank-based tests (Wilcoxon, 1945), resampling (Efron, 1979) and cluster-robust inference (White, 1980; Cameron & Miller, 2015) — and it treats agreement between two AI runs as consistency evidence rather than validation. The main lesson is one the readings emphasise: verification is a property of the process — recorded evidence, independent recomputation and stated limits — not of a confident-looking output.

---

# 3. Verification (20%)

## 3.1 Independent verification performed by the author

The author independently verified the following **counts** using Terminal on their Mac (read-only shell commands; the exact commands for these counts are in `mistakes.md`) and independently recomputed the **headline mean goal difference** from the raw file:

| Claim | Method | Result |
|---|---|---|
| 380 matches | `wc -l` on the CSV (381 lines = 1 header + 380 data rows) | 380 data rows — confirmed |
| 20 home teams / 20 away teams | `cut`, `sort -u` | 20 / 20 — confirmed |
| 162 home wins | `awk -F, 'NR>1 && $8=="H" {n++} END {print n+0}'` | 162 — confirmed |

A note on the first row: `wc -l` prints **381**, because the file has a header and a trailing newline; the file therefore contains 381 lines, i.e. one header plus 380 matches. The AI re-ran the command on 16 November 2026 and recorded the exact output in `results/verification/awk_checks.txt` §5.

**Headline mean goal difference.** On 16 November 2026 the author ran the following command in Mac Terminal from the project folder (`my-analysis`):

```bash
awk -F, 'NR>1 {sum += $6-$7; n++} END {printf "Matches: %d\nAverage home advantage: %.6f goals\n", n, sum/n}' data/raw/premier_league_2025_26.csv
```

It returned:

```
Matches: 380
Average home advantage: 0.302632 goals
```

This is a human-performed, independent recomputation of the headline mean directly from the raw CSV: 0.302632 goals per match, which rounds to the **+0.3026** reported in §1.5.1 (`results/goals_summary.csv`). It confirms the point estimate only. The author did **not** recompute the standard deviation, confidence interval, test statistics or p-values; those were checked by the AI assistant (§3.2–3.3), with the limits set out in §3.5.

These checks confirm the row count, team counts, home-win count and headline mean goal difference that anchor the downstream results. They do **not** establish that the dataset is error-free. Two further points are stated plainly:

- The author's checks cover **counts and the headline mean goal difference**. No human independently recomputed the p-values, confidence intervals, test statistics or the remaining means; those verifications are AI-performed (§3.2–3.3).
- `plan.md`'s verification item 2 also promised an `awk` recomputation of the H/D/A shares, mean goals and mean shots on target by the author. The author has since recomputed the headline **mean goal difference** (above), but not the separate home/away goal means, the H/D/A shares or the shots-on-target means; the full set was run by the AI assistant on 16 November 2026 and is reported as such in §3.2 — those are not the author's checks.

## 3.2 Verification performed by AI (OpenCode)

The following checks were performed by the AI assistant and are distinguished from the author's checks above. Dates are given because some checks were added on 16 November 2026.

*Performed during the original analysis (15 November 2026):*
- **Recount of the CSV structure** with Python's `csv.reader`: 132 fields in the header and in each of the 380 data rows — resolving the 132-vs-133 column discrepancy (§2.1, error 5).
- **Read-only pandas load** confirming shape (380, 132) on load and (380, 133) after adding a derived column — establishing the root cause of error 5.
- **Clopper–Pearson recalculation, both variants**: two-sided exact 95% CI [0.5264, 0.6456] and one-sided [0.5359, 1.0000] — confirming the corrected interval now in `results/test_results.csv` and the nature of error 2.
- **MD5 integrity checks** of the raw file before and after both autonomous scripts (`results/autonomous/qc_summary.json`; `results/autonomous/analysis_results.json`). Note that the *first* version of the after-analysis check was the tautology in error 3; the passing check reported here is from the corrected re-run.
- **Sidedness/CI alignment audit** across the two runs before any numerical comparison (`results/analysis_comparison.md` §0) — the gate that made the cross-run comparison valid.
- **Full cross-run comparison**, written to `results/analysis_comparison.md`.
- **Execution-log inspection** establishing which interpreter and library versions produced each set of stored results (§2.3; `results/autonomous/agent_mistakes.md`, #4).

*Added on 16 November 2026 (new verification evidence):*
- **Independent shell (`awk`) recount** of outcome counts, mean goals and mean shots on target, plus a check that `FTR` matches the sign of `FTHG − FTAG` in all 380 rows. All values reproduce the stored results; 0 FTR mismatches. Commands and raw output: `results/verification/awk_checks.txt`.
- **Independent recomputation of the core statistics** in `src/verification_independent.py`, using hand-coded formulae and **no scipy or statsmodels calls**: regularised incomplete beta (continued fraction) for the t tail, exact binomial pmf/CDF, Clopper–Pearson by bisection on the exact tails, Wilcoxon rank sums with a tie- and continuity-corrected normal approximation, and a hand-coded cluster-robust Poisson sandwich estimator. Output: `results/verification/independent_verification.json` and `.md`. **47 checks: 45 reproduce the stored values directly, and the remaining 2 are reconciled by the documented small-sample correction for cluster-robust standard errors** — see §3.3.
- **Correction of the Wilcoxon statistic explanation** after recomputing T⁺ and T⁻ under both `alternative` settings (§2.1, error 7).

Attribution: these are AI-performed checks. The checks performed during the original analysis (15 November 2026) were run by the same GLM-5.3-Flash Free model that produced the analyses; the checks added on 16 November 2026 were run by DeepSeek V4.1 Flash Free (§3.4). In both cases they are independent *code*, not independent *authors*, and they cannot detect an error shared by both implementations (for example, a systematic misreading of what a column means).

## 3.3 Statistical verification

**Sidedness alignment first.** The supervised run's primary p-values are one-sided; the autonomous run is two-sided throughout. Before comparing anything, the audit fixed the rule: **every p-value compared is two-sided, and every CI is two-sided**. Under that rule the runs agree exactly: t = 3.6424 with two-sided p = 0.000308; Wilcoxon two-sided p = 0.000145; binomial two-sided p = 0.004581. Comparing a one-sided p with a two-sided p would have manufactured a spurious factor-of-two discrepancy.

**Why exact agreement is partly expected.** The supervised paired `ttest_rel` and the autonomous one-sample `ttest_1samp` on the same differences are the same computation expressed twice, so their identical t and p values are not independent evidence. The Wilcoxon statistics differ only because the two runs requested different alternatives: T⁺ = 24051 (one-sided) versus min(T⁺, T⁻) = 14175 (two-sided). Re-running scipy 1.18.1 on the same data under both `alternative` settings reproduces both of those numbers, so the difference is the `alternative` argument, not the library version (§2.1, error 7).

**Convergence across CI definitions.** Three interval constructions — normal approximation (±1.96 × SE), exact t-based, and percentile bootstrap (10,000 resamples) — give [0.1398, 0.4655], [0.1393, 0.4660] and [0.1395, 0.4632] for the mean goal difference. Agreement within ~0.001 goals corroborates the **interval construction**; because all three use the same 380 differences, it says nothing about whether the data are correct.

**Convergence across library versions.** Because of the environment discrepancy (§2.3), the identical core statistics were produced under scipy 1.16.3 (autonomous) and 1.18.1 (supervised). This is weak but genuine cross-version corroboration: the stored values are not an artefact of one library build.

**Independent confirmation of the headline mean.** The author's own `awk` recomputation (§3.1) reproduces the mean goal difference (0.302632, rounding to +0.3026) directly from the raw file. That check is independent of Python, scipy and statsmodels, and it is the only statistical quantity recomputed by a human in this project. The uncertainty estimates, test statistics and p-values remain AI-verified: no human recomputed those.

**Independent recomputation (new, 16 November 2026).** `src/verification_independent.py` re-derived the core quantities without scipy or statsmodels. Results (`results/verification/independent_verification.md`):

- **45 of the 47 checks reproduce the stored value directly**: counts, means, SDs, t statistics and p-values (0.000308; 3.6424), both CIs, Cohen's d, the Wilcoxon rank sums and p-values, the exact binomial p, the Clopper–Pearson interval, the team-level PPG test, the Poisson IRR and the market-benchmark p (0.7174), and the sensitivity analysis.
- **The remaining 2 checks are reconciled rather than discrepant.** Both concern one choice: the cluster-robust standard error of the Poisson home coefficient (the second is the p-value computed from it). Without a small-sample correction the hand-coded sandwich gives SE = 0.0598 (p = 0.00022); with the documented correction factor G/(G−1)·(N−1)/(N−k) = 1.0540 it gives SE = 0.0614 (p = 0.000319), reproducing the stored values exactly. This identifies the variant that statsmodels applies (the corrected CRVE) and confirms that the stored result is reproducible; it is not an error in that result. The 20-cluster caveat is stated in §1.8.
- **Limit of this check:** the Wilcoxon p-values are compared against a normal approximation (what scipy uses at n = 276), not an exact permutation enumeration. They agree to ~10⁻⁶.

**External anchor.** The market benchmark is the only element of either analysis that uses information from outside the dataset: the observed home-win share (42.63%) is not significantly different from the de-vigged market-implied 43.68% (p = 0.717). It bounds the win rate against an external expectation; it does **not** validate the goal-difference magnitude, and a non-significant test is not evidence of equivalence.

**Robustness convergence.** The supervised sensitivity check (drop the 5 largest |GD| matches) and the autonomous robustness set (season halves, promoted-club exclusion, blowout exclusion) leave the conclusion unchanged, in the same direction and of similar magnitude. These checks overlap substantially and should be read as one robustness story, not several.

**The caveat, stated plainly.** None of this — including the exact two-run agreement and the new independent recomputation — proves the results correct. Both original analyses used the same dataset, the same model (GLM-5.3-Flash Free), the same libraries and the same AI-assisted workflow, and the recomputation was written within the same OpenCode harness (though by a different model, DeepSeek V4.1 Flash Free; §3.4); a shared error, such as a systematic misreading of a column, would survive all of it. The strongest remaining check is external: confirming the raw results against an official league source, which has not been done (§3.5).

## 3.4 Reproducibility

- **Seeds:** 42 (supervised; set at the top of the script, though the supervised analysis performs no resampling, so the seed is unused); 202526 (autonomous bootstrap). The statistics themselves were computed by deterministic scripts rather than by generative-model calls; the models wrote and ran those scripts, and their model and session provenance is recorded below.
- **Environments:** as documented in §2.3 — the supervised results come from the declared project venv; the autonomous results from the Anaconda system interpreter, which does not satisfy the declared `statsmodels >= 0.15.0` floor. The environment determination is based on the cached execution logs' command lines and the current PATH resolution; a reader re-running the pipeline today with bare `python3` would get the Anaconda environment, and with `uv run` the declared one.
- **Declared dependencies:** statsmodels, pandas and matplotlib are declared; **scipy is not**, despite being used directly. Remediation recommended but not applied (`results/autonomous/agent_mistakes.md`, #4). The analyses rely on NumPy (Harris et al., 2020), SciPy (Virtanen et al., 2020) and statsmodels (Seabold & Perktold, 2010).
- **Script ↔ output mapping:** Appendix A maps every result file to its producing script, including the new verification artefacts.
- **Data discipline:** `data/raw/` never modified (MD5 verified); derived tables written only to `data/derived/` and `results/`; row counts printed after every load/filter/drop (AGENTS.md rule 2).
- **No version control:** the project has no commits, so file-level provenance rests on the documented logs and timestamps rather than on a history.

### AI model and session provenance

| Phase | Provider | Model ID | Model family / version | Exact build | Session |
|---|---|---|---|---|---|
| Supervised analysis | `opencode` | `glm-5.3-flash-free` | GLM 5.3 | **Unknown** | `ses_e1fe1e270ffeP70EvS1jMVmtpj` |
| Autonomous analysis | `opencode` | `glm-5.3-flash-free` | GLM 5.3 | **Unknown** | `ses_e1fbfcbf0ffeBbMoP0Mdhreq2S` |
| Independent final-report review | `opencode` | `deepseek-v4.1-flash-free` | DeepSeek 4.1 | **1017** (catalog-derived) | `ses_e1fa11e59ffedKKCnmeWjFbSby` |
| Report revisions and verification | `opencode` | `deepseek-v4.1-flash-free` | DeepSeek 4.1 | **1017** (catalog-derived) | `ses_e1fa11e59ffedKKCnmeWjFbSby` (same session as phase 3) |

These identifications come from the per-message model metadata in OpenCode's SQLite session store (`~/.local/share/opencode/opencode.db`, tables `session_v2` and `session_message`): every assistant message records `model.providerID` and `model.id`, and the session-level `model` field agrees. In the sessions mapped to the four phases, all 56 assistant messages in the supervised session and all 15 in the autonomous session record `opencode/glm-5.3-flash-free`; all 17 review messages and all 125 revision-and-verification messages in the 11:17–11:48 window record `opencode/deepseek-v4.1-flash-free`. The separate comparison-and-draft session also records GLM-5.3-Flash Free (47/47 assistant messages), which is why the draft reviewed by DeepSeek is described as GLM-generated. No assistant message lacks a model field, and no session contains more than one model value. All four sessions record OpenCode harness version **2.3.0**.

The supervised and autonomous sessions ran on 15 November 2026; the review began on 15 November at 19:01, and the revisions and verification ran on 16 November 2026 (11:17–11:48). The cached catalog resolves the aliases to `zhipuai/glm-5.3-flash` (release 2026-08-26) and `deepseek/deepseek-v4.1-flash-1017` (release 2026-10-17); `opencode` is the gateway provider, not the upstream model owner.

- **The two analyses were separate sessions but not independent models.** Both used GLM-5.3-Flash Free; their agreement is same-model consistency, not cross-model validation.
- **The review was model-independent of the draft, but not of the revision.** DeepSeek V4.1 Flash Free independently reviewed the GLM-5.3-Flash Free draft, but the review and the subsequent revisions and verification ran in the same DeepSeek session, so the reviewer and the reviser are the same model.
- **Identifiers, not weights.** The session metadata establishes the model identifiers requested from the provider, not the exact backend weights that actually served the requests; free-tier aliases can be re-routed without changing the identifier.
- **GLM's exact build remains unknown.** The runtime record carries only `glm-5.3-flash-free`; no build or date suffix was recorded.
- **DeepSeek's build is catalog-derived.** The `1017` suffix (`deepseek/deepseek-v4.1-flash-1017`) comes from the models.dev catalog cached on 16 November 2026 at 13:04, after the runs; the runtime records say only `4.1`.

The available OpenCode log does not record per-session model selection, so the SQLite session store is the primary provenance record.

## 3.5 Remaining limitations and unverified claims

Honest accounting of what this project has **not** established:

1. **Raw-data correctness is the single biggest open risk.** Both QC passes verify *completeness* (row counts, team balance, missingness, duplicates), and the new check verifies *internal consistency* (`FTR` matches the scoreline in all 380 rows). Neither verifies *correctness*: a systematic error such as swapped home/away scores would pass every check run here and reverse the entire conclusion. Independent confirmation against an external source (e.g. official league records) has not been performed.
2. **No human has independently recomputed the inferential statistics.** The author's Terminal recomputation confirms the headline mean goal difference (§3.1), but not its standard deviation, confidence interval or any p-value; those rest on the AI-written recomputation. That recomputation used a different model (DeepSeek V4.1 Flash Free) from the two analyses (GLM-5.3-Flash Free; §3.4), but it was still AI-written within the same OpenCode workflow, so it is not a human check. An independent implementation of the inferential statistics by a different author or toolchain (e.g. R) remains the strongest available check and has not been done.
3. **The Wilcoxon p-values were verified only against a normal approximation**, not an exact permutation calculation.
4. **Agent-injected external facts are unverified.** The promoted-clubs list (Leeds, Burnley, Sunderland) and Big Six membership came from the autonomous agent's own knowledge, not the dataset; the promoted-exclusion robustness result depends on them.
5. **Several secondary choices were not sensitivity-checked:** bootstrap seed stability (single seed 202526), the de-vig method, the season-half split at the 190th chronological match (not checked against a round boundary), the Poisson-binomial versus binomial formulation of the market test, and the club-level zero handling in the team-level Wilcoxon.
6. **Twenty clusters is a small number** for cluster-robust inference; no wild-cluster bootstrap or small-sample-robust alternative was run.
7. **Attribution.** The binomial-CI error (error 2) was found in external review of the AI output, and the corrected interval was re-verified by OpenCode; it was not found by the author's own calculation. The author's verified contributions remain the counts in §3.1.
8. **Environment provenance** rests on cached command-line logs and the current PATH resolution (§2.3), and **errors 3–6 cannot be inspected in their pre-fix state** because the project has no version-control history.

---

# 4. Conclusion

Home advantage in the 2025/26 Premier League was statistically significant by every method applied — paired t-test, Wilcoxon signed-rank, exact binomial test, team-level paired tests and a cluster-robust Poisson count model. The estimated magnitude is approximately **+0.30 goals and +0.38 points per match**, with home teams winning 58.7% of decided matches. The effect size is **small** (Cohen's d ≈ 0.19), appears in both halves of the season, survives extreme-score, promoted-club and blowout exclusions, holds for 15 of 20 clubs, and is consistent with the home-win rate implied by the opening betting odds (a non-significant difference, p = 0.717, which is not proof of equivalence). It appeared in attacking output (shots, shots on target, corners) and in fewer yellow cards for home teams at a similar foul count, with roughly two-thirds of the goal advantage already accrued by half-time. No causal mechanism is claimed, and none could be supported by this design.

The project's methodological contribution is its own audit trail: seven confirmed AI errors — all of labels, counts, checks or process rather than in any test statistic, p-value, point estimate or conclusion — caught by human scrutiny, external review, the agent's own logging, cross-run comparison and a review of the draft; a separation of confirmed errors from methodological concerns and from limitations; and a verification section that distinguishes the author's checks from AI-performed checks, states which Python environment produced each set of results, records the model and session provenance for each phase (§3.4), and reports what remains unverified. The consistency between the two AI runs is genuine but bounded evidence: they shared the model (GLM-5.3-Flash Free), the dataset, the toolchain and the workflow, so agreement confirms consistency, not accuracy. The author's own Terminal recomputation reproduces the headline mean goal difference from the raw CSV (0.302632 vs +0.3026), while the AI-performed independent recomputation added on 16 November 2026 reproduces 45 of the 47 checked quantities directly; the remaining two are reconciled by applying the documented small-sample correction for cluster-robust standard errors, which reproduces the stored values. The recommended next steps are external validation of the raw results against official league records and an independent reimplementation of the inferential statistics by a different author or toolchain.

---

# References

Amodei, D., Olah, C., Steinhardt, J., Christiano, P., Schulman, J., & Mané, D. (2016). Concrete problems in AI safety. *arXiv:1606.06565*. https://arxiv.org/abs/1606.06565

Cameron, A. C., & Miller, D. L. (2015). A practitioner's guide to cluster-robust inference. *Journal of Human Resources, 50*(2), 317–372. https://doi.org/10.3368/jhr.50.2.317

Clopper, C. J., & Pearson, E. S. (1934). The use of confidence or fiducial limits illustrated in the case of the binomial. *Biometrika, 26*(4), 404–413. https://doi.org/10.1093/biomet/26.4.404

Cohen, J. (1988). *Statistical power analysis for the behavioral sciences* (2nd ed.). Lawrence Erlbaum Associates.

Efron, B. (1979). Bootstrap methods: Another look at the jackknife. *The Annals of Statistics, 7*(1), 1–26. https://doi.org/10.1214/aos/1176344552

Football-Data.co.uk. (2026). *English Premier League 2025/26: Results, match statistics and odds* [Data set]. https://www.football-data.co.uk/englandm.php (raw file: `data/raw/premier_league_2025_26.csv`, documented in `data/README.md`; accessed November 2026)

Harris, C. R., Millman, K. J., van der Walt, S. J., Gommers, R., Virtanen, P., Cournapeau, D., Wieser, E., Taylor, J., Berg, S., Smith, N. J., Kern, R., Picus, M., Hoyer, S., van Kerkwijk, M. H., Brett, M., Haldane, A., del Río, J. F., Wiebe, M., Peterson, P., … Oliphant, T. E. (2020). Array programming with NumPy. *Nature, 585*, 357–362. https://doi.org/10.1038/s41586-020-2649-2

Pollard, R. (2008). Home advantage in football: A current review of an unsolved puzzle. *The Open Sports Sciences Journal, 1*, 12–14. https://doi.org/10.2174/1875399X00801010012

Raji, I. D., Smart, A., White, R. N., Mitchell, M., Gebru, T., Hutchinson, B., Smith-Loud, J., Theron, D., & Barnes, P. (2020). Closing the AI accountability gap: Defining an end-to-end framework for internal algorithmic auditing. In *Proceedings of the 2020 Conference on Fairness, Accountability, and Transparency* (pp. 33–44). ACM. https://doi.org/10.1145/3351095.3372873

Sculley, D., Holt, G., Golovin, D., Davydov, E., Phillips, T., Ebner, D., Chaudhary, V., Young, M., Crespo, J.-F., & Dennison, D. (2015). Hidden technical debt in machine learning systems. In *Advances in Neural Information Processing Systems 28* (pp. 2503–2511). https://papers.nips.cc/paper_files/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html

Seabold, S., & Perktold, J. (2010). Statsmodels: Econometric and statistical modeling with Python. In *Proceedings of the 9th Python in Science Conference* (pp. 92–96). https://doi.org/10.25080/Majora-92bf1922-011

Virtanen, P., Gommers, R., Oliphant, T. E., Haberland, M., Reddy, T., Cournapeau, D., Burovski, E., Peterson, P., Weckesser, W., Bright, J., van der Walt, S. J., Brett, M., Wilson, J., Millman, K. J., Mayorov, N., Nelson, A. R. J., Jones, E., Kern, R., Larson, E., … Vázquez-Baeza, Y. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*, 261–272. https://doi.org/10.1038/s41592-019-0686-2

White, H. (1980). A heteroskedasticity-consistent covariance matrix estimator and a direct test for heteroskedasticity. *Econometrica, 48*(4), 817–838. https://doi.org/10.2307/1912934

Wilcoxon, F. (1945). Individual comparisons by ranking methods. *Biometrics Bulletin, 1*(6), 80–83. https://doi.org/10.2307/3001968

---

# Appendix A — Provenance map: every result → source file → producing script

**Scripts:**
- `S1` = `src/analysis_home_advantage.py` (supervised; supervised results in `results/`)
- `S2` = `src/autonomous/01_qc_data.py` (autonomous QC)
- `S3` = `src/autonomous/02_analysis_home_advantage.py` (autonomous analysis; outputs in `results/autonomous/`)
- `S4` = `src/verification_independent.py` (independent recomputation added 16 November 2026; outputs in `results/verification/`)

| Result | Source file | Script |
|---|---|---|
| 380 matches, 20 teams, complete round-robin, 0 unparsed dates, no duplicates, missingness profile, raw-file MD5 | `results/autonomous/qc_summary.json` | S2 (`n_columns_raw` = 132, `n_columns_incl_derived` = 133) |
| Column count of raw CSV = 132 (header + all 380 rows) | independent `csv.reader` check; documented in `results/autonomous/agent_mistakes.md` #3 | AI-performed check (not a project script) |
| Outcome shares: H 162 (42.63%), D 104 (27.37%), A 114 (30.00%) | `results/outcome_counts.csv`; identical in `results/autonomous/analysis_results.json` (descriptive) | S1 Part 1; S3 |
| Mean goals 1.5263 / 1.2237; mean GD +0.3026; CI [0.1398, 0.4655] | `results/goals_summary.csv` | S1 Part 1 |
| SD of goal difference 1.6196 | `results/verification/independent_verification.json` | S4 |
| Paired t-test GD: t = 3.6424, p(one-sided) = 0.000154, p(two-sided) = 0.000308, d = 0.1869, CI [0.1398, 0.4655] | `results/test_results.csv` | S1 Part 2 |
| Wilcoxon GD: two-sided W = 14175 (T⁺ = 24051), p(two-sided) = 0.000145, 104 zeros dropped | `results/test_results.csv` (p-values; its `statistic` column stores T⁺ = 24051); two-sided statistic in `results/autonomous/analysis_results.json` and `results/verification/independent_verification.json` | S1 Part 2; S3; S4 |
| Paired t-test SOT: t = 3.7376, p = 0.000214 (two-sided), d = 0.1917, CI [0.3004, 0.9628] | `results/test_results.csv` | S1 Part 2 |
| Wilcoxon SOT: two-sided W = 21770 (T⁺ = 35183), p = 0.000167, 43 zeros dropped | `results/test_results.csv` (p-values; `statistic` column stores T⁺ = 35183); two-sided statistic in `results/verification/independent_verification.json` | S1 Part 2; S4 |
| Exact binomial: 162/276 = 58.70%, p(one-sided) = 0.00229, p(two-sided) = 0.004581; two-sided CI [0.5264, 0.6456] (corrected); one-sided CI [0.5359, 1.0000] | `results/test_results.csv` | S1 Part 2 |
| SOT means 4.5026 / 3.8711; diff +0.6316; d = 0.1917 | `results/sots_summary.csv`; also `results/autonomous/performance_variables.csv` | S1 Part 2; S3 |
| Sensitivity (n = 375): mean +0.2960, CI [0.1392, 0.4528], t = 3.6989, p(two-sided) = 0.000249, d = 0.191 | `results/sensitivity_summary.csv` | S1 Part 3 |
| Five excluded matches (\|GD\| = 5, 5, 4, 4, 4) | `results/sensitivity_excluded_matches.csv` | S1 Part 3 |
| Charts 1–4 (outcome counts; means; GD histogram; SOT boxplots) | `results/chart1_outcome_counts.png`, `results/chart2_means_goals_sot.png`, `results/chart3_goal_diff_histogram.png`, `results/chart4_sot_boxplots.png` | S1 Part 4 |
| Autonomous descriptives (incl. median GD = 0), full test log, seeds, endpoints | `results/autonomous/analysis_results.json` | S3 |
| Team-level tests: PPG 1.5526 vs 1.1737, diff +0.379, t = 4.087, p = 0.000628; Wilcoxon p = 0.00158 | `results/autonomous/analysis_results.json`; per-club table `results/autonomous/per_team_home_away.csv` | S3 |
| Wilcoxon GD (autonomous): two-sided W = 14175, p = 0.000145; bootstrap CI [0.1395, 0.4632] | `results/autonomous/analysis_results.json` | S3 |
| Dispersion 0.929; Poisson GLM IRR 1.247, CI [1.106, 1.407], p = 0.000319 (SE 0.0614, corrected CRVE); uncorrected SE 0.0598, p = 0.00022 | `results/autonomous/analysis_results.json`; `results/verification/independent_verification.json` | S3; S4 |
| Market benchmark: implied 43.68/24.54/31.78 vs observed 42.63/27.37/30.00; binomial p = 0.717 | `results/autonomous/analysis_results.json` | S3 |
| Six performance variables with Wilcoxon p and bootstrap CIs; half-time GD +0.195 (p = 0.000717) | `results/autonomous/performance_variables.csv`; `results/autonomous/analysis_results.json` | S3 |
| Robustness: halves +0.347 (p = 0.0048) / +0.258 (p = 0.0242); promoted-excluded n = 272, +0.254, p = 0.0102; blowout-excluded n = 372, +0.309, p < 0.0001; 15/4/1 team-direction; Big Six 0.2374 (n = 198) vs rest 0.3736 (n = 182) | `results/autonomous/robustness_summary.csv` | S3 |
| Shell recount: H/D/A counts, mean goals 1.526316 / 1.223684, mean SOT 4.502632 / 3.871053, 0 FTR mismatches, `wc -l` = 381 lines | `results/verification/awk_checks.txt` | AI-performed shell check (16 November 2026) |
| Author's own `awk` recomputation of the headline mean goal difference: 380 matches, 0.302632 goals | Command and output quoted in §3.1 | Author-performed shell check (16 November 2026) |
| Independent recomputation: 47 checks — 45 match directly, 2 reconciled by the documented CRVE small-sample correction; SD, T⁺/T⁻, hand-coded p-values, Clopper–Pearson, Poisson sandwich | `results/verification/independent_verification.json`, `.md`, `run_console.log` | S4 (16 November 2026) |
| Autonomous findings narrative | `results/autonomous/findings.md` | S2, S3 (prose) |
| Agent mistake log (errors 3–6 of §2.1; environment discrepancy) | `results/autonomous/agent_mistakes.md` | maintained alongside S2, S3 |
| Supervised mistake log (errors 1–2 and 7 of §2.1; chi-square concern) | `mistakes.md` | maintained alongside S1 |
| Cross-run comparison; sidedness audit; environment evidence summary | `results/analysis_comparison.md` | AI-performed comparison (this project) |
| Dataset schema, column meanings, missingness, source | `data/README.md` | read-only inspection (documented there) |
| Research plan, hypothesis, methods, assumptions | `plan.md` | approved plan (version 2) |

# Appendix B — Sidedness and CI conventions used in this report

| Quantity | Convention |
|---|---|
| Hypothesis-test p-values compared across runs | **Two-sided** (one-sided values shown in parentheses where relevant) |
| CIs for means (GD, SOT) | **Two-sided**; supervised: mean ± 1.96 × SE (normal approximation); autonomous: exact t-based and percentile bootstrap |
| CI for win proportion | **Two-sided exact Clopper–Pearson** [0.5264, 0.6456], computed from a two-sided `binomtest` object (post-correction) |
| Wilcoxon statistic | **Two-sided statistic min(T⁺, T⁻)** in the results table (14175 for goals, 21770 for shots on target). T⁺ is quoted only where the one-sided statistic is explicitly discussed (24051; 35183) |
| One-sided quantities | Reported only where labelled, never compared against two-sided values |
| Cluster-robust standard error | statsmodels' small-sample-corrected CRVE (SE 0.0614); the uncorrected variant (0.0598) is reported for transparency |

---

*End of report. All statistical results referenced above are stored in `results/`; no analysis script, dataset or statistical result was modified in the preparation of this report. The independent verification artefacts in `results/verification/` were added on 16 November 2026 and are attributed to the AI assistant.*
