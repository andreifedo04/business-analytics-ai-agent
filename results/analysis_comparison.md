# Comparison: Supervised vs Autonomous Home-Advantage Analyses

**Created:** 15 November 2026 · by OpenCode (comparison only). **Annotated:** 6 December 2026 (pre-submission reporting corrections; original baseline retained in commit `5081cc8`).

**Sources (all numbers below trace to these files, per AGENTS.md rule 3):**

| Run | Script | Result files |
|---|---|---|
| Supervised (plan.md Parts 1–3) | `src/analysis_home_advantage.py` | `results/outcome_counts.csv`, `results/goals_summary.csv`, `results/test_results.csv`, `results/sots_summary.csv`, `results/sensitivity_summary.csv`, `results/sensitivity_excluded_matches.csv` |
| Autonomous (independent agent) | `src/autonomous/01_qc_data.py`, `src/autonomous/02_analysis_home_advantage.py` | `results/autonomous/qc_summary.json`, `analysis_results.json`, `per_team_home_away.csv`, `performance_variables.csv`, `robustness_summary.csv`, `findings.md`, `agent_mistakes.md` |

Both runs used the same read-only dataset `data/raw/premier_league_2025_26.csv`
(MD5 `e7cf36c12c5d48d02c66516b36b3b417`, verified unchanged by the autonomous run's
hash checks). The autonomous run states it did not read `plan.md`, `mistakes.md`, or
`results/` outside its own directory; this comparison is the first side-by-side look.

---

## 0. Sidedness and CI definitions — checked before comparing

This was verified first because the two runs used **different conventions**, and
comparing a one-sided p against a two-sided p would be invalid.

| | Supervised | Autonomous |
|---|---|---|
| Primary test sidedness | **One-sided** (H₁: home > away), two-sided also reported | **Two-sided throughout**, α = 0.05 |
| CI for mean goal difference | mean ± 1.96·SE (normal approximation), two-sided | t-based CI from `ttest_1samp.confidence_interval()` (two-sided) + percentile bootstrap (10,000 resamples, seed 202526) |
| CI for win proportion | Clopper–Pearson exact, two-sided (after bug fix, see §5) | none computed |
| p-values to compare | `p_two_sided` column of `test_results.csv` | `p` in `analysis_results.json` statlog |

**Rule used in the table below:** every p-value compared is **two-sided**, and every
CI is **two-sided**. One-sided values from the supervised run are shown only in
parentheses and labelled. Where the supervised run used a normal-approximation CI
(1.96·SE) and the autonomous run used a t-critical CI, the difference at n = 380 is
negligible (t₀.₉₇₅,₃₇₉ ≈ 1.966 vs 1.96) — endpoints agree to ~0.001 goals.

---

## 1. Main numerical findings, side by side

### 1.1 Shared core (identical computations, independently coded)

| Quantity | Supervised | Autonomous | Agreement |
|---|---|---|---|
| Matches / teams | 380 / 20 | 380 / 20 | ✅ exact |
| Home / draw / away wins | 162 / 104 / 114 (42.63% / 27.37% / 30.00%) | 162 / 104 / 114 (42.63% / 27.37% / 30.00%) | ✅ exact |
| Mean home goals (FTHG) | 1.5263 | 1.5263 | ✅ exact |
| Mean away goals (FTAG) | 1.2237 | 1.2237 | ✅ exact |
| Mean goal difference (FTHG − FTAG) | +0.3026 | +0.3026 | ✅ exact |
| 95% CI for mean GD (two-sided) | [0.1398, 0.4655] (±1.96·SE) | [0.1393, 0.4660] (t-based); bootstrap [0.1395, 0.4632] | Agree closely; normal vs t endpoints differ by ~0.00052, bootstrap differs slightly more |
| Paired t-test, GD (t) | 3.6424 | 3.6424 | ✅ exact |
| p (two-sided) | 0.000308 | 0.000308 | ✅ exact |
| p (one-sided, supervised only) | (0.000154) | — | — |
| Wilcoxon on GD, p (two-sided) | 0.000145 | 0.000145 | Same at reported precision; two-sided W = 14175 in both. The supervised T⁺ = 24051 belongs to `greater`. The earlier explanation as a library reporting convention was incorrect (error 7); the active CSV now records both statistics. Both drop 104 zeros. |
| Cohen's d (paired, GD) | 0.1869 | not computed | — |
| Sign test / binomial, decided matches (162/276 = 58.70%), p (two-sided) | 0.004581 | 0.004581 | ✅ exact (supervised one-sided: 0.00229) |
| 95% CI for home-win proportion | [0.5264, 0.6456] (Clopper–Pearson exact, two-sided) | not computed | — |
| Shots on target: mean diff (HST − AST) | +0.6316 | +0.6316 | ✅ exact |
| SOT: p (two-sided) — t-test / Wilcoxon | 0.000214 / 0.000167 | 0.000167 (Wilcoxon only) | ✅ exact |
| SOT: 95% CI for diff | [0.3004, 0.9628] (±1.96·SE) | [0.2974, 0.9605] (bootstrap) | ✅ agree to ~0.003 |

The supervised run's primary framed test (paired `ttest_rel`) and the autonomous
run's one-sample `ttest_1samp` on the differences are mathematically equivalent, so
exact agreement of t and p is expected, not a coincidence.

### 1.2 Findings unique to the autonomous run

| Quantity | Value | Source |
|---|---|---|
| Team-level paired t-test (n = 20 clubs, home PPG vs own away PPG) | 1.5526 vs 1.1737 PPG, diff **+0.379**, t = 4.087, p = 0.000628 | `analysis_results.json` |
| Team-level paired Wilcoxon (n = 20) | p = 0.00158 | `analysis_results.json` |
| Poisson GLM (760 team-match rows), home IRR | **1.247** (95% CI 1.106–1.407), p = 0.000319; cluster-robust SEs by team | `analysis_results.json` |
| Overdispersion diagnostic | Pearson dispersion 0.929 → no overdispersion; negative-binomial fit agrees (IRR 1.247, p = 0.000385) | `analysis_results.json` |
| Market benchmark (de-vigged AvgH/D/A) | implied home win 43.68% vs observed 42.63%; binomial p = 0.717 → consistent | `analysis_results.json` |
| Half-time goal difference | +0.195 already (Wilcoxon p = 0.000717), vs +0.303 full-time | `analysis_results.json` |
| 6 performance variables (Wilcoxon + bootstrap CI) | shots +2.68, SOT +0.63, corners +0.79, fouls −0.34 (ns), yellows −0.42, reds −0.003 (ns) | `performance_variables.csv` |
| Robustness: season halves | 1st half +0.347 (p = 0.0048), 2nd half +0.258 (p = 0.0242) | `robustness_summary.csv` |
| Robustness: exclude promoted clubs | n = 272, +0.254, p = 0.0102 | `robustness_summary.csv` |
| Robustness: exclude blowouts (\|GD\| ≥ 4) | n = 372, +0.309, p < 0.0001 | `robustness_summary.csv` |
| Robustness: team-level direction | 15 of 20 clubs better at home, 4 reversed, 1 even | `robustness_summary.csv`, `per_team_home_away.csv` |
| Big Six vs rest (descriptive only) | mean GD +0.237 (n=198) vs +0.374 (n=182); no test run by design | `robustness_summary.csv` |

### 1.3 Findings unique to the supervised run

| Quantity | Value | Source |
|---|---|---|
| Sensitivity: exclude the 5 largest \|goal difference\| matches | n = 375, mean diff +0.2960, CI [0.1392, 0.4528], t = 3.6989, p(two-sided) = 0.000249, Wilcoxon p(one-sided) = 7.146e-05, d = 0.191 — conclusion unchanged | `sensitivity_summary.csv`, `sensitivity_excluded_matches.csv` |
| Full test battery also on shots on target (t-test + Wilcoxon, both sidednesses) | see §1.1 | `test_results.csv` |
| Four charts + `sots_summary.csv` | descriptive | `results/chart*.png`, `sots_summary.csv` |

---

## 2. Statistical methods each approach selected

| Purpose | Supervised | Autonomous |
|---|---|---|
| Primary goal endpoint | Paired t-test on FTHG − FTAG (one-sided primary, two-sided reported) | One-sample t-test on GD vs 0 (two-sided), declared primary endpoint in advance |
| Robust companion (goals) | Wilcoxon signed-rank (one-sided primary, two-sided reported) | One-sample Wilcoxon + paired Wilcoxon on goals |
| Win probability | Exact binomial test on decided matches (one-sided primary, two-sided reported) | Sign test via `binomtest` (two-sided) + binomial vs de-vigged market-implied probability |
| Shots on target | Same t-test + Wilcoxon battery | Wilcoxon + bootstrap CI (part of 6-variable set) |
| Uncertainty quantification | Normal-approximation CIs (±1.96·SE); Clopper–Pearson exact for proportion | t-based CIs + percentile bootstrap (10,000 resamples, seed 202526) |
| Count modelling | none | Poisson GLM with team-clustered SEs; dispersion diagnostic; negative-binomial robustness |
| Dependence structure | Flagged as a limitation in `test_results.csv` notes; not modelled | Team-level paired tests (n=20) + cluster-robust SEs — modelled |
| Robustness / sensitivity | Exclusion of 5 largest \|GD\| matches (plan.md step) | Season halves, promoted-club exclusion, blowout exclusion, Big Six split, team-direction count |
| Descriptive extensions | Outcome shares, goal/SOT means, 4 charts | Per-team home/away table, 6 performance variables, half-time timing, market benchmark |
| Data QC | Assertions: row count, team count, missingness, duplicate fixtures | Same checks + date parsing, 19/19 home-away balance per club, 20-column missingness, MD5 integrity before and after |

**Overlap:** paired t-test, Wilcoxon, exact binomial on decided matches, SOT diff,
descriptive shares. The autonomous run added 9 distinct method families; the
supervised run's unique inferential contribution is the planned 5-match sensitivity
exclusion and the full two-sidedness bookkeeping.

## 3. Decisions the autonomous agent made without user guidance

Per its own `findings.md`, it worked without reading `plan.md`, `mistakes.md`, or the
existing `results/`. Independent decisions include:

1. **Primary endpoint declared in advance** (GD from the home perspective) with an
   explicit multiple-testing note (~10 paired tests; everything else secondary).
2. **Two-sided testing convention throughout** (vs plan.md's one-sided primary).
3. **Team as the unit of analysis** for the dependence problem: paired tests over
   20 clubs' home vs away PPG, and cluster-robust SEs grouped by club in the GLM.
4. **Count-model choice**: Poisson GLM justified by a dispersion diagnostic first,
   with negative binomial held in reserve — rather than t-tests only.
5. **Bootstrap CI** parameters: 10,000 resamples, seed 202526 (vs the supervised
   seed 42; neither seed affects the deterministic tests).
6. **Market benchmark**: de-vigging AvgH/AvgD/AvgA by the proportional method and
   testing observed vs implied home-win share — an external reference neither
   requested nor present in plan.md.
7. **Which secondary variables matter**: 6 performance variables, half-time timing.
8. **Robustness set**: season-half split at the chronological midpoint (190/190),
   exclusion of promoted clubs, blowout threshold |GD| ≥ 4, Big Six descriptive
   split, and the 15/20 direction count.
9. **External knowledge injected**: promoted clubs (Leeds, Burnley, Sunderland) and
   Big Six membership from its own football knowledge — not from the dataset.
10. **Integrity protocol**: MD5 hash of the raw file before QC and after analysis,
    with an assert that the two match.
11. **What not to test**: deliberately ran no significance test on the Big Six
    split, calling it confounded with team strength.

## 4. Differences in results, assumptions and interpretations

**Results.** No numerical discrepancy on any shared quantity: means, t, Wilcoxon
p, and the binomial p agree exactly, and the CIs agree to within the expected
normal-vs-t difference. Different convention (one- vs two-sided primary) changes
which p is "headline" but not any conclusion: under either convention all shared
tests are significant at α = 0.05.

**Assumptions.**
- *Independence*: the supervised run assumes approximately independent matches and
  only flags team clustering in a note; the autonomous run actively mitigates it
  (team-level pairing, clustered SEs) but does not eliminate it. This is the
  largest methodological difference, and it favours the autonomous design.
- *Normality of diffs*: the supervised run leans on CLT with n = 380; the
  autonomous run adds rank-based and resampling alternatives, so it leans on the
  assumption less.
- *Poisson mean = variance*: autonomous only; checked (dispersion 0.93).
- *Market efficiency*: autonomous only; assumed, not tested; the de-vig method
  (proportional) is one of several, and this sensitivity was not examined.
- *Wilcoxon zero handling*: both drop the 104 zero goal differences (default
  `zero_method="wilcox"`); neither states a preference for an alternative. The
  autonomous team-level Wilcoxon also silently drops zero differences (Chelsea's
  home/away PPG are exactly equal), leaving 19 informative pairs — not documented.

**Interpretation.**
- Both conclude a real, moderate home advantage (~0.30 goals/match). The
  autonomous run adds "~0.38 points/match" and a normality anchor via the market
  ("2025/26 looks like a normal-sized home advantage, not an anomaly").
- The autonomous interpretation of the card gap ("penalised less at constant
  fouls → possible refereeing effect") goes one interpretive step beyond its data;
  it correctly hedges with "I am not sure" per AGENTS.md rule 6.
- The supervised run makes no mechanism claims at all; the autonomous run names
  candidate mechanisms (crowd, travel, familiarity) only to disclaim them.
- Neither makes a causal claim (rule 6 respected in both).

**Small inconsistency found during this comparison (RESOLVED 15 November 2026):**
`findings.md` says the raw file has **132 columns**, while `qc_summary.json`
previously recorded **133** under `n_columns`. Root cause: script
`01_qc_data.py` captured `df.shape[1]` *after* adding the derived `DateParsed`
column, so the JSON counted 132 raw columns + 1 derived = 133 and mislabelled it
as the raw file's column count. Independently verified with Python's `csv.reader`
(132 header fields, 132 fields in each of 380 data rows) and a read-only pandas
load (132 → 133 after `DateParsed`). The correct raw-file count is **132**, as
`findings.md` states. No statistical result was affected — the column count is
descriptive metadata and no calculation depends on it. The QC script now records
both `n_columns_raw` (132) and `n_columns_incl_derived` (133); see mistake #3 in
`results/autonomous/agent_mistakes.md`.

## 5. Errors identified during each run and corrections

### Supervised run (from `mistakes.md`)

| Error | Type | Correction |
|---|---|---|
| Plan Step 0 stated **6** analysis columns but listed **7** | Confirmed enumeration error (caught by the user counting the list) | `assert len(KEEP) == 7` added to the script; mistake logged |
| Proposed chi-square GOF vs equal thirds does not test the research question | Methodological concern (user identified) | Dropped as inferential test; exact binomial on decided matches carries the win-share claim |
| Binomial 95% CI reported as **[0.5359, 1.0000]** labelled two-sided — actually **one-sided** (inherited from the `alternative="greater"` test object) | Confirmed labelling/CI bug (caught during an external review of the output — not by the author's own recalculation; both variants were then recomputed by OpenCode) | CI now computed from a two-sided `binomtest` object; one-sided interval reported separately, labelled "(lower bound only)"; `test_results.csv` regenerated; conclusion unchanged |
| `scipy` used but not declared in `pyproject.toml` | Reproducibility caveat (in script header) | `scipy` and `numpy` are now declared and locked; the historical autonomous outputs remain from the Anaconda run. Correction applied 6 Dec 2026 |

### Autonomous run (from `agent_mistakes.md`)

| Error | Type | Correction |
|---|---|---|
| Final integrity check was `assert raw_hash_after == raw_hash_after` — a tautology that would pass even if the raw file had been modified | Confirmed logic bug (self-comparison) | Rewritten to compare against the before-analysis MD5 stored in `qc_summary.json`; re-run passes; raw MD5 verified unchanged |
| `ppg_diff` referred to as `ppe_diff` in one log string | Cosmetic | Historical log said fixed, but a residual string remained in the script and stored JSON; corrected in both on 6 Dec 2026; no numeric impact |

**~~Not logged anywhere~~ Initially not logged (found in this comparison); later logged as mistake #3** in `results/autonomous/agent_mistakes.md`: the 132-vs-133 column-count discrepancy in `findings.md` (§4). The supervised run's analogous "count what you list" lesson (Issue 1) applies here too.

## 6. Did the additional autonomous methods genuinely improve the analysis?

**Genuine improvements (would change a careful reader's confidence):**
- **Team-level paired tests and cluster-robust SEs.** The supervised run's main
  inferential gap was that 380 matches are not 380 independent observations. The
  autonomous run addresses this three ways, and the effect survives (team-level
  t = 4.09, p = 0.0006; 15/20 clubs positive, a descriptive count rather than a
  club-level test). This is a real strengthening, not
  decoration.
- **Market benchmark.** The odds columns supply an additional benchmark, not external fixture verification. The approximate binomial comparison (p = 0.72) fails to reject the mean implied home-win rate; it does not establish historical normality or equivalence. The match-specific probabilities differ, and odds calibration, independence and de-vig choices are unverified.
- **Declared primary endpoint + multiple-testing note.** The supervised run's
  plan.md sidesteps multiplicity structurally; the autonomous run's explicit
  caveat is honest and useful given ~10 tests.
- **Dispersion diagnostic before GLM.** Good practice; makes the Poisson result
  interpretable rather than assumed.

**Useful but limited value:**
- **Bootstrap CI:** [0.1395, 0.4632] vs the supervised normal CI [0.1398, 0.4655] —
  near-identical. It is reassurance about the parametric CI, not new information.
  Seed-stability across seeds was not checked (single seed 202526).
- **Negative binomial fit:** redundant once dispersion = 0.93 shows no
  overdispersion; kept as a robustness formality.
- **Six performance variables / half-time timing:** descriptive breadth. Valuable
  for the "how is it reflected in performance" half of the question (which the
  supervised run, limited to SOT, answers thinly), but each is a secondary test,
  and the yellow-card interpretation (refereeing) is not established by these data.

**Not an improvement:**
- The **Big Six split** is correctly left untested, but as presented it invites a
  comparison that is confounded with team strength.
- **Blowout exclusion (|GD| ≥ 4, 8 matches)** largely overlaps the supervised
  sensitivity check (top-5 |GD| exclusion, 5 matches); both are useful, neither
  adds much beyond confirming the same conclusion.

**Overall verdict:** yes — the autonomous additions materially improve the
*robustness of the inference to the independence assumption* and add one genuinely
new external benchmark, while the rest is mostly corroborative. They do **not**
change the headline result, which both runs establish with the same three
convergent tests (t, Wilcoxon, binomial).

## 7. Results still requiring independent verification

Agreement between the two runs is **not evidence of accuracy**: both analysed the
same 380-row file, with the same statistical library families (different historical versions), written by
the same agent lineage. Shared errors — e.g. a mis-specified variable, a subtly
wrong column mapping, or a data problem in the raw file itself — would replicate
across both. The following were outstanding in the original comparison; the dated updates below distinguish what was subsequently checked:

1. **The raw dataset itself.** Row count, team count, the 162 home wins (user's
   `awk` checks, `mistakes.md`), and — added 16 Nov 2026 — score–result
   consistency (FTR vs FTHG/FTAG, 0 mismatches in 380 rows,
   `results/verification/awk_checks.txt`) have been independently confirmed.
   Dates, odds columns and outliers have **not** been independently re-checked by
   either run, and none of these checks compares the data against an external
   source — the autonomous QC checks completeness, not correctness (e.g. a
   swapped home/away score would pass every check run and flip the entire
   conclusion).
2. ~~**132 vs 133 column count** in `findings.md` vs `qc_summary.json`~~ **RESOLVED
   (15 Nov 2026):** raw CSV has 132 columns (verified independently via
   `csv.reader`; all 380 rows have 132 fields). Root cause: `01_qc_data.py`
   counted `df.shape[1]` after adding the derived `DateParsed` column, so the
   JSON's `n_columns: 133` described the augmented DataFrame, not the file. No
   statistical result depends on the column count. Fixed: the QC script now
   records `n_columns_raw: 132` and `n_columns_incl_derived: 133`; see mistake
   #3 in `results/autonomous/agent_mistakes.md`.
3. **Promoted-clubs and Big Six lists** — external facts injected by the agent;
   verify against a league source before using the promoted-exclusion robustness
   result.
4. **Market benchmark details** — de-vig by the proportional method is one choice
   among several; recompute with an alternative (e.g. power/logit methods) before
   relying on the p = 0.72 "matches expectations" claim. Also note the binomial
   test treats 380 matches as independent Bernoulli trials with a common probability equal to the mean implied probability. Under independence and heterogeneous probabilities the count is Poisson-binomial, so this is an approximation.
5. **Team-level Wilcoxon zero handling** — Chelsea's exactly-equal home/away PPG
   is dropped by default, leaving 19 pairs; confirm this is intended and consider
   reporting the zero-method used.
6. **Season-half split at the 190th chronological match** — verify it corresponds
   to a meaningful round boundary; a split mid-round mixes teams with unequal
   games played.
7. **Bootstrap seed stability** — rerun the percentile bootstrap under other seeds
   to confirm the CI endpoints are stable to Monte-Carlo noise.
8. **Declared dependencies** — resolved: SciPy, NumPy and statsmodels are now declared and locked. The 6 December baseline reproduction used the lock-matching environment; the original Anaconda run remains historical.
9. **Yellow-card / refereeing interpretation** — descriptive only; any write-up
   should keep it as a hypothesis, not a finding (no test of fouls-adjusted cards
   was run).
10. **Cross-library confirmation of the shared core numbers** — the strongest
    available check would be recomputing the t, Wilcoxon, and binomial results
    with an independent implementation (e.g. R or a from-scratch calculation), the
    way the external review of the output caught the CI bug in §5.

**Update (16 November 2026).** Items 1 and 10 have since been partly addressed by
new verification work, performed by the AI assistant and recorded separately:
`results/verification/awk_checks.txt` (shell `awk` recount of outcome counts, mean
goals and mean shots on target; FTR-vs-scoreline consistency for all 380 rows;
correct row-count reporting) and `results/verification/independent_verification.md`
(47 checks recomputed with hand-coded formulae, no scipy/statsmodels; 45 reproduce
the stored values, the 2 flagged items are the uncorrected vs corrected
cluster-robust standard errors — the corrected variant reproduces the stored SE).
None of this constitutes independent confirmation of the raw data against an
external source, which remains open.

**Update (6 December 2026).** The author completed the primary paired t-test in Excel, including both confidence-interval conventions and effect size. The baseline four-script reproduction confirmed 16 byte-identical and two numerically equivalent generated files. See `evidence/verification_summary.md`; external fixture accuracy and live skill behaviour remain unverified.

---

## Bottom line

The two runs agree on shared core quantities to the reported precision once sidedness is aligned
(two-sided p: 0.000308 t-test, 0.000145 Wilcoxon, 0.004581 binomial; mean GD
+0.3026; closely overlapping two-sided CIs). The autonomous run's distinctive
contribution is partially addressing team-level dependence and adding a within-dataset market benchmark; the supervised run's is the plan-driven sensitivity exclusion and
rigorous sidedness bookkeeping (including a corrected CI bug). Neither run's
mutual agreement establishes accuracy: the dataset's external correctness, the agent's external football facts, and shared method choices remain limitations, and the items in §7 that remain open should be verified before any of
this is treated as final.
