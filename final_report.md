# Home Advantage in the 2025/26 Premier League — A Business Analytics AI Project Report

**Author:** Andrei Fedorov
**Date:** 15 November 2026
**Project:** Comparing a supervised and an autonomous AI analysis of home advantage, with full verification audit

---

## Abstract

This report examines whether home advantage remained statistically significant in the 2025/26 English Premier League and how it is reflected in match performance. Two independent analyses of the same read-only dataset were conducted: a supervised pipeline executed against an approved research plan, and an autonomous AI agent run that planned its own methodology. Both reached the same headline conclusion — home teams scored on average **+0.303 goals per match more than away teams** (two-sided p = 0.000308), a statistically significant but **small** effect (Cohen's d ≈ 0.19) — and the autonomous run added converging evidence from team-level, count-model, bootstrap and market-benchmark methods. The project also documents five confirmed AI errors and their corrections, several methodological concerns that were identified and resolved before or during analysis, an investigation into which Python environment actually produced each set of results, and an explicit account of what remains unverified. Because both analyses used the same dataset and the same statistical libraries, their agreement is treated throughout as consistency evidence, **not** as proof of accuracy.

*Provenance statement:* every numerical result in this report is traceable to a file in `results/` and to the script that produced it; the full mapping appears in Appendix A. This discipline (AGENTS.md rule 3) is applied to prose numbers as well as tables.

---

# 1. Analysis (50%)

## 1.1 Research question and hypothesis

**Research question** (from `plan.md`, unchanged since the original plan):

> Is home advantage still significant in the 2025/26 Premier League, and how is it reflected in match performance?

**Hypothesis:** home teams score more goals and have more shots on target than away teams.

**Design caveat, declared in advance:** this is an observational analysis of one season's fixtures. Any difference found is an *association*; nothing in the design supports the claim that *playing at home causes* better performance. No causal claims are made anywhere in this report.

## 1.2 Dataset and data integrity

| Property | Value | Source |
|---|---|---|
| File | `data/raw/premier_league_2025_26.csv` | `data/README.md` |
| Matches | 380 | `data/README.md`; verified by the author (§3.1) |
| Columns | 132 | verified independently via Python's `csv.reader` (§3.2); see also §2.1, error 5 |
| Teams | 20 (each with exactly 19 home and 19 away games) | `results/autonomous/qc_summary.json` ← `src/autonomous/01_qc_data.py` |
| Season span | 15 Aug 2025 – 24 May 2026, complete double round-robin | `data/README.md`; `qc_summary.json` |
| Source | football-data.co.uk, division E0 | `data/README.md` |

The file has a UTF-8 BOM (read with `encoding="utf-8-sig"`) and dd/mm/yyyy dates. All match-metadata, result, half-time-result, match-statistics and referee columns are complete (0 missing values); only some bookmaker odds columns have structural missingness (`data/README.md`). The raw file was **never modified** (AGENTS.md rule 1): its MD5 hash (`e7cf36c12c5d48d02c66516b36b3b417`) was recorded before the autonomous QC step and verified unchanged after both autonomous scripts ran (`results/autonomous/qc_summary.json`; `results/autonomous/analysis_results.json`, both ← `src/autonomous/01_qc_data.py` and `src/autonomous/02_analysis_home_advantage.py`).

An earlier version of the autonomous QC summary reported the column count as 133; this was a provenance error (the count was taken after a derived column was added), investigated, corrected and documented in §2.1 (error 5). The correct count of the original CSV is **132**.

The supervised analysis worked from a 7-column analysis table (`HomeTeam`, `AwayTeam`, `FTHG`, `FTAG`, `FTR`, `HST`, `AST`), persisted to `data/derived/matches_core.csv` ← `src/analysis_home_advantage.py`. The autonomous analysis additionally used half-time goals, all six match-statistics pairs, and the average closing/opening odds columns.

## 1.3 Statistical methodology — supervised pipeline

The supervised pipeline (`src/analysis_home_advantage.py`, executing `plan.md` v2) was structured in four parts: descriptives, hypothesis tests, a sensitivity check, and visualisations.

**Primary test — paired t-test on goal differences.** For each match, the paired difference d = FTHG − FTAG was tested against zero (H₀: mean difference = 0). Pairing is structurally correct: each match contributes one home and one away observation under identical conditions. Reported: t statistic, two-sided and one-sided p-values, two-sided 95% CI for the mean difference, and Cohen's d (paired). The same battery was applied to shots on target (HST − AST).

**Stated assumptions** (AGENTS.md rule 7):
- *Independence of matches* — a **known limitation**: the same 20 clubs appear in ~38 matches each, so observations share team-level factors and standard errors may be somewhat optimistic. The supervised analysis flagged this in the output notes but did not model it; §1.4 describes how the autonomous run mitigated it.
- *Approximate normality of differences* — goals are small discrete integers, so exact normality is doubtful; with n = 380 the t-test is robust to moderate non-normality (central limit theorem). Checked via the histogram (Figure 3) and the Wilcoxon companion test.
- *No missing values* in analysed columns — asserted before testing.

**Companion robustness test — Wilcoxon signed-rank** on the same paired differences, with the 104 zero goal-differences (the drawn matches) dropped, per scipy's default `zero_method`. Mild additional assumption: differences symmetric around the median under H₀.

**Secondary check — exact binomial test** on decided matches (draws excluded): H₀: P(home win) = 0.5. This directly tests whether home teams win more often than away teams and replaced a proposed chi-square goodness-of-fit test that was removed before implementation (see §2.2).

**Sensitivity analysis:** the primary tests were re-run excluding the 5 matches with the largest |goal difference| (ties broken deterministically; the five excluded matches are listed in `results/sensitivity_excluded_matches.csv` ← `src/analysis_home_advantage.py`).

**Sidedness and CI conventions (explicit).** All 95% confidence intervals are two-sided; one-sided p-values are reported only for the directional hypothesis tests and are labelled as such. Goal-difference and shots-on-target CIs use the normal approximation (mean ± 1.96 × SE); the win-proportion CI is the two-sided exact Clopper–Pearson interval. The supervised run used the one-sided p-value as its *primary* reported quantity — a defensible convention given a directional hypothesis, but one that matters for cross-run comparison (§3.3).

## 1.4 Statistical methodology — autonomous extension

The autonomous run (`src/autonomous/01_qc_data.py`, `02_analysis_home_advantage.py`; findings reported in `results/autonomous/findings.md`) states that it worked **without reading** `plan.md`, `mistakes.md`, or the existing `results/` directory, and made its own methodological decisions:

- **Declared primary endpoint in advance:** match goal difference (FTHG − FTAG, home perspective), with all other endpoints marked secondary/descriptive and an explicit multiple-testing caveat (~10 paired tests were run).
- **Two-sided tests throughout** (α = 0.05) — its own convention, independent of the plan.
- **Team-level paired tests (n = 20 clubs):** each club's home points-per-game against its own away points-per-game. This directly addresses the dependence limitation that the supervised pipeline could only flag: clubs, not matches, are the units of analysis.
- **Poisson GLM on long-format goals** (760 team-match rows) with a home indicator and **cluster-robust standard errors grouped by club**, preceded by a Pearson dispersion diagnostic (0.929 → no overdispersion) and followed by a negative-binomial robustness fit.
- **Percentile bootstrap CI** for the mean goal difference (10,000 resamples, seed 202526).
- **Market benchmark:** de-vigged (proportional method) implied probabilities from the average odds columns (`AvgH`/`AvgD`/`AvgA`), against which the observed outcome shares were tested — the only piece of *external* information in either run.
- **Six performance variables** (shots, shots on target, fouls, corners, yellow cards, red cards) tested with paired Wilcoxon plus bootstrap CIs; a half-time goal-difference comparison for timing.
- **Robustness checks:** first vs second half of the season (split at the chronological midpoint, 190/190), exclusion of matches involving promoted clubs, exclusion of blowouts (|GD| ≥ 4), a descriptive Big Six vs rest split (deliberately not significance-tested, as the split is confounded with team strength), and a count of clubs whose home PPG exceeds their away PPG.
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
| 95% CI for mean GD | [0.1398, 0.4655] | `results/goals_summary.csv` |
| Mean home shots on target | 4.5026 | `results/sots_summary.csv`; `results/autonomous/performance_variables.csv` |
| Mean away shots on target | 3.8711 | `results/sots_summary.csv`; `results/autonomous/performance_variables.csv` |
| Mean SOT difference | +0.6316, 95% CI [0.3004, 0.9628] | `results/sots_summary.csv`; `results/test_results.csv` |

### 1.5.2 Hypothesis tests

All values from `results/test_results.csv` ← `src/analysis_home_advantage.py` Part 2 unless noted. Two-sided p-values are shown as the comparable quantities (the supervised run's one-sided values are given in parentheses); see §3.3 for why this alignment matters.

| Test | Statistic | p (two-sided) | Effect size | 95% CI (two-sided) |
|---|---|---|---|---|
| Paired t-test, GD (n = 380) — *primary* | t = 3.6424 | **0.000308** (one-sided: 0.000154) | Cohen's d = 0.1869 — **small** | [0.1398, 0.4655] |
| Wilcoxon signed-rank, GD (104 zeros dropped) | W = 24051 | **0.000145** (one-sided: 7.2×10⁻⁵) | d = 0.1869 | — |
| Paired t-test, SOT (n = 380) | t = 3.7376 | **0.000214** (one-sided: 0.000107) | d = 0.1917 — **small** | [0.3004, 0.9628] |
| Wilcoxon signed-rank, SOT (43 zeros dropped) | W = 35183 | **0.000167** (one-sided: 8.3×10⁻⁵) | d = 0.1917 | — |
| Exact binomial, home wins among 276 decided matches | k = 162 | **0.004581** (one-sided: 0.00229) | 58.70% home win share | **[0.5264, 0.6456]** (Clopper–Pearson exact, corrected — see §2.1, error 3) |

Every test rejects its null at α = 0.05. The effect size is, however, **small**: Cohen's d ≈ 0.19 sits at the boundary of Cohen's conventional "small" threshold (0.2). The correct plain-language reading is that home advantage in 2025/26 was statistically detectable but modest in practical magnitude — roughly a third of a goal per match, not a dominant effect.

### 1.5.3 Autonomous-run results (all from `results/autonomous/analysis_results.json` ← `src/autonomous/02_analysis_home_advantage.py`)

- **Core agreement:** one-sample t-test on GD gives t = 3.6424, two-sided p = 0.000308, mean +0.3026, t-based 95% CI [0.1393, 0.4660] — identical to the supervised two-sided values; the bootstrap CI (10,000 resamples) is [0.1395, 0.4632]; the one-sample Wilcoxon gives p = 0.000145. The Wilcoxon statistic is labelled 14175 rather than 24051 (different scipy reporting conventions for the same test).
- **Team-level tests (n = 20 clubs):** mean home PPG 1.5526 vs away PPG 1.1737, difference +0.379 points per match; paired t-test t = 4.087, p = 0.000628; paired Wilcoxon p = 0.00158.
- **Poisson GLM** (goals ~ home indicator, 760 rows, cluster-robust SEs by club): incidence-rate ratio **1.247** (95% CI 1.106–1.407, p = 0.000319) — home teams scored roughly 25% more goals per match. The negative-binomial robustness fit agreed (IRR 1.247, p = 0.000385) after the dispersion diagnostic showed no overdispersion (0.929).
- **Market benchmark:** de-vigged implied shares were home 43.68%, draw 24.54%, away 31.78%, against observed 42.63% / 27.37% / 30.00%. A binomial test of the observed home-win share against the implied 43.68% gives **p = 0.717**: the 2025/26 home advantage was statistically indistinguishable from what the betting market expected — a normal-sized advantage, not an anomaly. (This test assumes odds efficiency and treats matches as independent Bernoulli trials; the de-vig method choice was not sensitivity-checked — §3.5.)
- **Performance variables** (`results/autonomous/performance_variables.csv`): home teams took more shots (+2.68, Wilcoxon p < 10⁻¹⁰), more shots on target (+0.63, p = 0.000167), and more corners (+0.79, p = 0.000158); committed a similar number of fouls (−0.34, p = 0.148, not significant); received ~0.42 fewer yellow cards (p < 10⁻⁵); red cards were too rare to interpret (p = 0.881). Half-time goal difference was already +0.195 (p = 0.000717), i.e. roughly two-thirds of the full-time +0.303 was accrued by the interval.
- **Robustness checks** (`results/autonomous/robustness_summary.csv`): first half of season +0.347 (p = 0.0048); second half +0.258 (p = 0.0242); excluding promoted-club matches (n = 272) +0.254 (p = 0.0102); excluding blowouts |GD| ≥ 4 (n = 372) +0.309 (p < 0.0001); **15 of 20 clubs** had a better home PPG than away PPG, 4 reversed the pattern and 1 was exactly even (`results/autonomous/per_team_home_away.csv`). The Big Six/rest split (+0.237 vs +0.374 mean GD) is descriptive only and was deliberately not tested.

### 1.5.4 Sensitivity analysis (supervised)

Excluding the 5 largest |goal difference| matches (n = 375): mean difference +0.2960, CI [0.1392, 0.4528], t = 3.6989, two-sided p = 0.000249, d = 0.191 (`results/sensitivity_summary.csv` ← `src/analysis_home_advantage.py` Part 3). The CI still excludes zero and the direction is unchanged, so the conclusion does not depend on a handful of extreme results.

### 1.5.5 Cross-run consistency — and what it does and does not show

Once sidedness conventions were aligned (§3.3), the two runs agree **exactly** on every shared quantity: means, t statistics, two-sided p-values, and CIs overlapping within ~0.001 goals (full table in `results/analysis_comparison.md`). This consistency is meaningful but limited: **both analyses used the same 380-row dataset, the same statistical libraries (scipy/statsmodels/pandas), and were produced within the same AI-assisted workflow.** A data error, a mis-specified variable, or a subtly wrong column mapping would replicate across both runs. Agreement is therefore treated as *consistency evidence*, not as validation. The genuinely independent elements are: the author's Terminal counts (§3.1), the market benchmark (external odds data), and the fact that the two runs used different scipy versions yet produced identical core statistics (§3.4).

## 1.6 Visualisations

Four charts were produced by `src/analysis_home_advantage.py` Part 4 (all saved as PNG in `results/`; charts illustrate the numbers above and add none of their own):

1. **`chart1_outcome_counts.png`** — bar chart of H/D/A counts with percentage labels (162 / 104 / 114; values from `results/outcome_counts.csv`).
2. **`chart2_means_goals_sot.png`** — two-panel grouped bars of mean goals and mean shots on target, home vs away (1.5263 vs 1.2237; 4.5026 vs 3.8711; values from `results/goals_summary.csv` and `results/sots_summary.csv`).
3. **`chart3_goal_diff_histogram.png`** — histogram of per-match FTHG − FTAG with the zero line and the mean marked; doubles as the visual normality check for the primary t-test.
4. **`chart4_sot_boxplots.png`** — side-by-side boxplots of home and away shots on target.

## 1.7 Interpretation

The evidence is consistent with a **statistically significant but small home advantage in the 2025/26 Premier League**: approximately +0.30 goals and +0.38 points per match to the home side, a 42.6% overall home-win share rising to 58.7% of decided matches, and home teams scoring ~25% more goals per the count model. The effect was broad-based (15 of 20 clubs), present in both halves of the season, robust to excluding extreme matches, promoted-club matches, and blowouts, and of the size the betting market anticipated.

It manifested in attacking output (more shots, shots on target, corners) and in the card record (fewer yellows at a similar foul count). The card observation invites a refereeing interpretation, but the dataset cannot test it — no fouls-adjusted card model was run and none is claimed. What the data **cannot** do is separate mechanisms: crowd support, travel, familiarity and officiating are all confounded in the home/away designation, and I make no claim about which drives the effect. I am similarly not sure whether the ~0.14-goal gap between the Big Six and non-Big-Six splits means anything — no test was run on that split by design, because club group is confounded with team strength.

## 1.8 Limitations (analysis-level)

- **Independence/clustering:** matches share clubs. Mitigated by team-level pairing and cluster-robust standard errors in the autonomous run; not eliminated.
- **Single season:** one 380-match season; no cross-season comparison is possible from these data.
- **No xG:** performance proxies are shot-based counts, which are cruder than expected-goals measures.
- **Small effect size:** with d ≈ 0.19, the practical significance of the advantage is modest even though it is statistically unambiguous.
- **Odds data:** the market benchmark relies on `Avg*` aggregates whose exact bookmaker composition is not specified in the official key (`data/README.md`), and on an odds-efficiency assumption.
- **Multiple testing:** ~10 secondary tests were run in the autonomous analysis; the declared primary endpoint mitigates but does not remove the multiplicity concern.

---

# 2. Reflection (30%)

## 2.1 Confirmed AI errors

Five errors were confirmed and corrected over the course of the project. They are documented in `mistakes.md` (supervised run) and `results/autonomous/agent_mistakes.md` (autonomous run). A clear pattern runs through them: **none of the errors produced a wrong statistic; all of them produced wrong labels, counts or checks** — and they were found by independent scrutiny, not by the AI's own confidence.

| # | Error | Cause | How it was identified | Correction | Source |
|---|---|---|---|---|---|
| 1 | Plan stated the analysis needed **6** columns but listed **7** | Careless enumeration in generated prose | The author counted the listed names against the stated total | Column list corrected to 7; code now asserts `len(KEEP) == 7` so the claim is machine-checked | `mistakes.md`, Issue 1 |
| 2 | Binomial 95% CI reported as **[0.5359, 1.0000]** and labelled *two-sided*, when it was actually a **one-sided** lower-bound interval. The corrected two-sided exact (Clopper–Pearson) interval is **[0.5264, 0.6456]** | `scipy.stats.binomtest(...).proportion_ci()` inherits the **sidedness of the test object** it is called on; the interval was computed from a one-sided (`alternative="greater"`) test object while the label said two-sided | Identified during an **external review of the AI output**; OpenCode then recalculated both variants explicitly, confirming [0.5264, 0.6456] (two-sided) and [0.5359, 1.0000] (one-sided, lower bound only). The author did **not** personally recalculate this interval in Terminal | The script now builds the two-sided CI from a two-sided `binomtest` object, reports the one-sided interval separately and labelled "(lower bound only)"; `results/test_results.csv` was regenerated. p-values were unaffected (0.00229 one-sided, 0.004581 two-sided); the corrected interval still excludes 0.5 entirely, so the conclusion is unchanged | `mistakes.md`, "Binomial confidence-interval labelling error" (attribution corrected 15 Nov 2026) |
| 3 | Autonomous integrity check read `assert raw_hash_after == raw_hash_after` — comparing a value to itself, a tautology that would pass even if the raw file had been modified | Logic error in the final safety check: the before-analysis hash was never actually compared | Self-identified during the autonomous run; logged in the agent's own mistake file | Check rewritten to load the before-analysis MD5 from `qc_summary.json` and assert equality; re-run passes and matches the QC hash | `agent_mistakes.md`, #1 |
| 4 | Log string referred to `ppg_diff` as `ppe_diff` | Typo in a description string | Self-identified | Corrected; no numeric output affected | `agent_mistakes.md`, #2 |
| 5 | `qc_summary.json` reported `"n_columns": 133` as the raw file's column count; the true count is **132** | The QC script captured `df.shape[1]` **after** adding the derived `DateParsed` column, so the JSON counted 132 raw columns + 1 derived = 133 and mislabelled it as a property of the file | Found during the supervised-vs-autonomous comparison; independently verified with Python's `csv.reader` (132 fields in the header and in all 380 data rows) and a read-only pandas load (132 on load, 133 after adding `DateParsed`) | Script corrected to record `n_columns_raw` (132) and `n_columns_incl_derived` (133) separately; QC summary regenerated (QC script only; no statistical analysis re-run). No statistical result depends on the column count | `agent_mistakes.md`, #3; `analysis_comparison.md` §4 |

Errors 2 and 3 share a root cause worth naming: in both cases the code **trusted what a library call or a variable appeared to say without checking what it actually inherited or compared**. A confidence interval silently inherited the sidedness of its parent test object; an assertion silently compared a value to itself.

## 2.2 Methodological concerns (distinct from confirmed errors)

The following were *not* calculation errors. Each was a defensible-looking choice that was identified as questionable and addressed — mostly before any code was written.

- **Chi-square goodness-of-fit against equal thirds** (proposed in plan v1). Mathematically valid, assumptions met — but its null hypothesis ("home wins, draws and away wins each occur one-third of the time") does not test home *superiority*: a significant result could be driven entirely by the draw rate, with home and away shares exactly equal. It was removed from the plan and replaced, for the win-share claim, by the exact binomial test on decided matches (`mistakes.md`, Issue 2).
- **One-sided vs two-sided primary convention.** The supervised plan reported one-sided p-values as primary (defensible for a directional hypothesis); the autonomous run chose two-sided throughout. The comparison adopted two-sided values throughout (§3.3). Neither choice is an error, but the report uses one consistent convention.
- **Normal-approximation CIs** (mean ± 1.96 × SE) rather than exact t-based intervals in the supervised run — negligible at n = 380 (t-based and bootstrap CIs agree within ~0.001), but a choice worth stating.
- **Silent Wilcoxon zero handling.** Both runs used scipy's default, which drops zero differences: 104 zero goal-differences (the draws) and, at team level, Chelsea's exactly even home/away PPG (leaving 19 informative pairs). Neither run documented this choice; it should have been.
- **De-vig method.** The market benchmark used proportional de-vigging of average odds, one of several standard methods, without sensitivity analysis; the odds-efficiency assumption is stated but untested.
- **Big Six split.** Presented descriptively by the autonomous run; correctly *not* significance-tested, because club group is confounded with team strength — but its presentation still invites an unconfounded reading.
- **Refereeing interpretation of the card gap.** "Fewer yellows at constant fouls" is one interpretive step beyond what was tested; it is flagged as a hypothesis, not a finding.
- **Redundant negative-binomial fit.** Kept as a robustness formality after the dispersion diagnostic (0.929) already showed no overdispersion.

## 2.3 Dependencies and the Python environment discrepancy

`pyproject.toml` declares `pandas`, `matplotlib` and `statsmodels` (>= 0.15.0). **`scipy` is used directly by both analysis scripts but is not declared** — it is present only as a transitive dependency. This is a genuine reproducibility gap.

Inspection of the cached execution logs (recorded command lines; documented in `agent_mistakes.md`, #4) established that the two runs were executed in **different environments**:

| Run | Command used | Interpreter | Library versions |
|---|---|---|---|
| Supervised (`src/analysis_home_advantage.py`) | `uv run python …` | Project venv (declared in `pyproject.toml`) | scipy 1.18.1, statsmodels 0.15.0 |
| Autonomous (`src/autonomous/01_qc_data.py`, `02_analysis_home_advantage.py`) | bare `python3 …` | **Anaconda system interpreter** (`/opt/anaconda3/bin/python3`) | scipy 1.16.3, statsmodels 0.14.6 |

The autonomous results were therefore produced **outside the declared project environment**. No numerical discrepancy resulted — the shared core statistics are identical across the two scipy versions, which also provides mild cross-version corroboration (§3.4) — but the risk is real: library defaults (for example, Wilcoxon zero handling) or numerics can change between versions, nothing in the output files records which environment produced them, and "rerunning the same analysis" would silently depend on which interpreter the caller invokes. Recommended remediation (documented, not yet applied): add `scipy` to `pyproject.toml`, run all project scripts via `uv run`, and log interpreter and library versions in each run's console output.

## 2.4 How the supervised and autonomous runs differed — including in how they failed

**Methodological differences (substantive):**
- The supervised run followed an approved plan line-by-line, including its sensitivity check and sidedness conventions; the autonomous run chose its own endpoint, tests and robustness set.
- The autonomous run **modelled the dependence problem** (team-level pairing, clustered SEs) that the supervised run could only *flag* as a limitation — the single most valuable methodological difference between the two.
- The autonomous run added the market benchmark, the only external reference point in the project; the supervised run's distinctive contributions were the plan-driven sensitivity exclusion and rigorous sidedness bookkeeping.

**Failure-mode differences:** the supervised run's confirmed errors were mostly at the *plan and labelling* level (the enumeration error, the CI mislabel) and were caught by external review of its output. The autonomous run's confirmed errors were at the *self-check* level — including a safety assertion that was itself broken (the tautological hash check) — meaning its mechanism for guaranteeing integrity needed the same scrutiny it applied to the data. Neither run produced a wrong statistic; both produced wrong metadata or labels, which is precisely the class of error that pure numerical agreement checks do not catch.

**What the autonomous agent decided alone:** the primary endpoint, the two-sided convention, the team-level and clustered designs, the bootstrap parameters, the market benchmark, the six secondary variables, the robustness set, the definitions of promoted clubs and the Big Six (injected from its own football knowledge — external facts, not dataset facts), the decision *not* to test the Big Six split, and the MD5 integrity protocol.

## 2.5 Lessons learned for future AI use

1. **Make every self-description machine-checkable.** The "6 columns vs a 7-item list" error would have been impossible with `assert len(cols) == len(names)` in place — which is exactly the fix adopted.
2. **Never trust a library label; verify the object it came from.** The CI bug arose because `proportion_ci()` inherits sidedness from its parent test object. Interval endpoints should be independently recomputed, as OpenCode did for the correction.
3. **Safety checks need safety checks.** A tautological assertion passed silently; an integrity check comparing a hash to itself is worse than no check, because it *creates* false confidence. Compare against an independently stored value.
4. **Capture provenance at the right moment.** The 133-column error came from recording metadata after mutating the DataFrame. Record file-level facts before deriving anything.
5. **A second AI run adds most value where the first was weakest.** The autonomous run did not correct any statistic, but it exposed a design gap (dependence handling) and, through comparison, one metadata bug.
6. **The human reviewer caught what the AI did not.** Issues 1–2 in `mistakes.md` were found by the author directly checking the AI's claims (counting a list, comparing a null hypothesis to the research question), and the binomial CI error was caught by external review of the output. AI self-verification is complementary to, not a substitute for, human scrutiny.
7. **Agreement is not accuracy.** Two AI runs sharing a dataset, a toolchain and a workflow will share their blind spots (developed in §3.3).

---

# 3. Verification (20%)

## 3.1 Independent verification performed by the author

The author independently verified the following **counts** using Terminal on their Mac (read-only shell commands; documented with the exact commands in `mistakes.md`):

| Claim | Method | Result |
|---|---|---|
| 380 matches | `wc -l` on the CSV | 380 — confirmed |
| 20 home teams / 20 away teams | `cut`, `sort -u` | 20 / 20 — confirmed |
| 162 home wins | `awk -F, 'NR>1 && $8=="H" {n++} END {print n+0}'` | 162 — confirmed |

These checks confirm the row count, team counts and the home-win count that anchor every downstream percentage. They do **not** establish that the dataset is error-free: date consistency, odds values and statistical outliers remain subject to the checks below and the limitations in §3.5.

## 3.2 Verification performed by AI (OpenCode)

The following checks were performed by the AI assistant, and are distinguished from the author's checks above:

- **Recount of the CSV structure** with Python's `csv.reader`: 132 fields in the header and in each of the 380 data rows — resolving the 132-vs-133 column discrepancy (`agent_mistakes.md`, #3).
- **Read-only pandas load** confirming shape (380, 132) on load and (380, 133) after adding a derived column — establishing the root cause of error 5.
- **Clopper–Pearson recalculation, both variants**: two-sided exact 95% CI [0.5264, 0.6456] and one-sided [0.5359, 1.0000] — confirming the corrected interval now in `results/test_results.csv` and the nature of the original error (§2.1, error 2).
- **MD5 integrity checks** of the raw file before and after both autonomous scripts (`qc_summary.json`; `analysis_results.json`).
- **Sidedness/CI alignment audit** across the two runs before any numerical comparison (`analysis_comparison.md` §0) — the gate that made the cross-run comparison valid.
- **Full cross-run comparison**, written to `results/analysis_comparison.md`.
- **Execution-log inspection** establishing which interpreter and library versions produced each set of stored results (`agent_mistakes.md`, #4).

## 3.3 Statistical verification

**Sidedness alignment first.** The supervised run's primary p-values are one-sided; the autonomous run is two-sided throughout. Before comparing anything, the audit fixed the rule: **every p-value compared is two-sided, and every CI is two-sided**. Under that rule the runs agree exactly: t = 3.6424 with two-sided p = 0.000308 in both; Wilcoxon two-sided p = 0.000145 in both; binomial two-sided p = 0.004581 in both. Comparing a one-sided p to a two-sided p would have manufactured a spurious factor-of-two discrepancy.

**Why exact agreement is partly expected.** The supervised primary test (paired `ttest_rel`) and the autonomous one-sample `ttest_1samp` on the same differences are mathematically equivalent, so their identical t and p values are not independent evidence — they are the same computation expressed twice. The Wilcoxon statistic labels differ (24051 vs 14175) purely through scipy's reporting convention for the same test.

**Convergence across CI definitions.** Three different interval constructions — normal approximation (±1.96 × SE), exact t-based, and percentile bootstrap (10,000 resamples) — give [0.1398, 0.4655], [0.1393, 0.4660] and [0.1395, 0.4632] respectively for the mean goal difference. Agreement within ~0.001 goals across methods is genuine corroboration of the parametric CI.

**Convergence across library versions.** Because of the environment discrepancy (§2.3), the identical core statistics were produced under scipy 1.16.3 (autonomous) and 1.18.1 (supervised). This is weak but real cross-version corroboration.

**External anchor.** The market benchmark is the only element of either analysis that uses information from outside the dataset: the observed home-win share (42.63%) did not differ significantly from the de-vigged market-implied 43.68% (p = 0.717). It anchors the effect size to an external expectation — subject to the odds assumptions noted in §1.5.3.

**Robustness convergence.** The supervised sensitivity check (drop the 5 largest |GD| matches) and the autonomous robustness set (season halves, promoted-club exclusion, blowout exclusion) all leave the conclusion unchanged, in the same direction and of similar magnitude.

**The caveat, stated plainly:** none of this — including the exact two-run agreement — proves the results correct. Both analyses used the same dataset, the same libraries and the same AI-assisted workflow; a shared error would replicate. The strongest available check, recomputing the core statistics with an independent implementation (for example R or a from-scratch calculation), has not yet been performed and is listed in §3.5.

## 3.4 Reproducibility

- **Seeds:** 42 (supervised, fixed per AGENTS.md rule 5); 202526 (autonomous bootstrap). No generative-model calls were made for any statistic, so rule 5's model-call logging requirement is satisfied vacuously.
- **Environments:** as documented in §2.3 — the supervised results come from the declared project venv; the autonomous results from the Anaconda system interpreter. The environment determination is based on the cached execution logs' command lines and the current PATH resolution; a reader re-running the pipeline today with bare `python3` would get the Anaconda environment, and with `uv run` the declared one.
- **Declared dependencies:** statsmodels, pandas, matplotlib are declared; **scipy is not**, despite being used directly. Remediation recommended but not applied (`agent_mistakes.md`, #4 note).
- **Script ↔ output mapping:** Appendix A maps every result file to its producing script.
- **Data discipline:** `data/raw/` never modified (MD5 verified); derived tables written only to `data/derived/` and `results/`; row counts printed after every load/filter/drop (AGENTS.md rule 2).

## 3.5 Remaining limitations and unverified claims

Honest accounting of what this project has **not** established:

1. **Raw-data correctness is the single biggest open risk.** Both QC passes verify *completeness* (row counts, team balance, missingness, duplicates), not *correctness*. A systematic error such as swapped home/away scores would pass every check run in this project and reverse the entire conclusion. Independent confirmation of results against an external source (e.g. official league records) has not been performed.
2. **No cross-library reimplementation.** The core statistics (t, Wilcoxon, binomial) have not been recomputed with an independent implementation; this is the strongest remaining verification available and is recommended before the results are treated as final.
3. **Agent-injected external facts are unverified.** The promoted-clubs list (Leeds, Burnley, Sunderland) and Big Six membership came from the autonomous agent's own knowledge, not the dataset; the promoted-exclusion robustness result depends on them.
4. **Bootstrap seed stability** was not checked (a single seed, 202526); the de-vig method was not sensitivity-tested; the season-half split at the 190th chronological match was not checked against a round boundary; the team-level Wilcoxon's silent dropping of Chelsea's zero difference was not documented.
5. **Attribution correction on record.** An earlier draft of `mistakes.md` credited the author with the Terminal recalculation of the binomial CI; that attribution was corrected on 15 November 2026 — the error was found in external review and the interval re-verified by OpenCode. The author's verified contributions remain the four counts in §3.1.
6. **Environment provenance** rests on cached command-line logs and the current PATH resolution (§2.3).

---

# 4. Conclusion

Home advantage in the 2025/26 Premier League was statistically significant by every method applied — paired t-test, Wilcoxon signed-rank, exact binomial test, team-level paired tests, and a cluster-robust Poisson count model — at approximately **+0.30 goals and +0.38 points per match**, with home teams winning 58.7% of decided matches. The effect size is **small** (Cohen's d ≈ 0.19), robust to extreme-score, promoted-club and blowout exclusions, broad-based across 15 of 20 clubs, and consistent in magnitude with the betting market's pre-season expectations. It appeared in attacking output (shots, shots on target, corners) and in fewer yellow cards for home teams at a similar foul count, with roughly two-thirds of the goal advantage already accrued by half-time. No causal mechanism is claimed, and none could be supported by this design.

The project's methodological contribution is its own audit trail: five confirmed AI errors — all of labels, counts or safety checks rather than statistics — caught by external review, human scrutiny and cross-run comparison, each corrected and logged; a clear separation of confirmed errors from methodological concerns; and a verification section that distinguishes the author's checks from AI-performed checks, documents which Python environment actually produced each set of results, and states precisely what remains unverified. The consistency between the two AI runs is genuine but bounded evidence: they shared the dataset, the toolchain and the workflow, so their agreement confirms consistency, not accuracy. The recommended next steps are an external validation of the raw results against official league records and a cross-library reimplementation of the core statistics.

---

# Appendix A — Provenance map: every result → source file → producing script

**Scripts:**
- `S1` = `src/analysis_home_advantage.py` (supervised; supervised results in `results/`)
- `S2` = `src/autonomous/01_qc_data.py` (autonomous QC)
- `S3` = `src/autonomous/02_analysis_home_advantage.py` (autonomous analysis; outputs in `results/autonomous/`)

| Result | Source file | Script |
|---|---|---|
| 380 matches, 20 teams, complete round-robin, 0 unparsed dates, no duplicates, missingness profile, raw-file MD5 | `results/autonomous/qc_summary.json` | S2 (column counts now `n_columns_raw` = 132, `n_columns_incl_derived` = 133) |
| Column count of raw CSV = 132 (header + all 380 rows) | independent `csv.reader` check; documented in `agent_mistakes.md` #3 | AI-performed check (not a project script) |
| Outcome shares: H 162 (42.63%), D 104 (27.37%), A 114 (30.00%) | `results/outcome_counts.csv`; identical in `analysis_results.json` (descriptive) | S1 Part 1; S3 |
| Mean goals 1.5263 / 1.2237; mean GD +0.3026; CI [0.1398, 0.4655] | `results/goals_summary.csv` | S1 Part 1 |
| Paired t-test GD: t = 3.6424, p(one-sided) = 0.000154, p(two-sided) = 0.000308, d = 0.1869, CI [0.1398, 0.4655] | `results/test_results.csv` | S1 Part 2 |
| Wilcoxon GD: W = 24051, p(one-sided) = 7.2×10⁻⁵, p(two-sided) = 0.000145, 104 zeros dropped | `results/test_results.csv` | S1 Part 2 |
| Paired t-test SOT: t = 3.7376, p = 0.000214 (two-sided), d = 0.1917, CI [0.3004, 0.9628] | `results/test_results.csv` | S1 Part 2 |
| Wilcoxon SOT: W = 35183, p = 0.000167 (two-sided), 43 zeros dropped | `results/test_results.csv` | S1 Part 2 |
| Exact binomial: 162/276 = 58.70%, p(one-sided) = 0.00229, p(two-sided) = 0.004581; two-sided CI [0.5264, 0.6456] (corrected); one-sided CI [0.5359, 1.0000] | `results/test_results.csv` | S1 Part 2 |
| SOT means 4.5026 / 3.8711; diff +0.6316; d = 0.1917 | `results/sots_summary.csv`; also `results/autonomous/performance_variables.csv` | S1 Part 2; S3 |
| Sensitivity (n = 375): mean +0.2960, CI [0.1392, 0.4528], t = 3.6989, p(two-sided) = 0.000249, d = 0.191 | `results/sensitivity_summary.csv` | S1 Part 3 |
| Five excluded matches (|GD| = 5,5,4,4,4) | `results/sensitivity_excluded_matches.csv` | S1 Part 3 |
| Charts 1–4 (outcome counts; means; GD histogram; SOT boxplots) | `results/chart1_outcome_counts.png`, `chart2_means_goals_sot.png`, `chart3_goal_diff_histogram.png`, `chart4_sot_boxplots.png` | S1 Part 4 |
| Autonomous descriptives (incl. median GD = 0), full test log, seeds, endpoints | `results/autonomous/analysis_results.json` | S3 |
| Team-level tests: PPG 1.5526 vs 1.1737, diff +0.379, t = 4.087, p = 0.000628; Wilcoxon p = 0.00158 | `results/autonomous/analysis_results.json`; per-club table `results/autonomous/per_team_home_away.csv` | S3 |
| Wilcoxon GD (autonomous): W = 14175, p = 0.000145; bootstrap CI [0.1395, 0.4632] | `results/autonomous/analysis_results.json` | S3 |
| Dispersion 0.929; Poisson GLM IRR 1.247, CI [1.106, 1.407], p = 0.000319; NB fit IRR 1.247, p = 0.000385 | `results/autonomous/analysis_results.json` | S3 |
| Market benchmark: implied 43.68/24.54/31.78 vs observed 42.63/27.37/30.00; binomial p = 0.717 | `results/autonomous/analysis_results.json` | S3 |
| Six performance variables with Wilcoxon p and bootstrap CIs; half-time GD +0.195 (p = 0.000717) | `results/autonomous/performance_variables.csv`; `analysis_results.json` | S3 |
| Robustness: halves +0.347 (p = 0.0048) / +0.258 (p = 0.0242); promoted-excluded n = 272, +0.254, p = 0.0102; blowout-excluded n = 372, +0.309, p < 0.0001; 15/4/1 team-direction; Big Six 0.2374 (n=198) vs rest 0.3736 (n=182) | `results/autonomous/robustness_summary.csv` | S3 |
| Autonomous findings narrative | `results/autonomous/findings.md` | S2, S3 (prose) |
| Agent mistake log (errors 3–5 of §2.1; environment discrepancy) | `results/autonomous/agent_mistakes.md` | maintained alongside S2, S3 |
| Supervised mistake log (errors 1–2 of §2.1; chi-square concern) | `mistakes.md` | maintained alongside S1 |
| Cross-run comparison; sidedness audit; environment evidence summary | `results/analysis_comparison.md` | AI-performed comparison (this project) |
| Dataset schema, column meanings, missingness, source | `data/README.md` | read-only inspection (documented there) |
| Research plan, hypothesis, methods, assumptions | `plan.md` | approved plan (v2) |

# Appendix B — Sidedness and CI conventions used in this report

| Quantity | Convention |
|---|---|
| Hypothesis-test p-values compared across runs | **Two-sided** (one-sided values shown in parentheses where relevant) |
| CIs for means (GD, SOT) | **Two-sided**; supervised: mean ± 1.96 × SE (normal approximation); autonomous: exact t-based and percentile bootstrap |
| CI for win proportion | **Two-sided exact Clopper–Pearson** [0.5264, 0.6456], computed from a two-sided `binomtest` object (post-correction) |
| One-sided quantities | Reported only where labelled, never compared against two-sided values |

---

*End of report. All statistical results referenced above are stored read-only in `results/`; no analysis script, dataset or statistical output was modified in the preparation of this report.*
