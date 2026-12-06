# Research Plan

## Research question

Is home advantage still significant in the 2025/26 Premier League, and how is it reflected in match performance?

*(Unchanged since the original plan; the dataset is unchanged: `data/raw/premier_league_2025_26.csv`.)*

## Hypothesis

Home teams score more goals and have more shots on target than away teams.

**Caveat (AGENTS.md rule 6):** even if the hypothesis is supported, this is an observational design. Any difference found is an association; it does not prove that *playing at home* causes better performance.

## Data

- Source: `data/raw/premier_league_2025_26.csv` (380 matches, 132 columns, full season 15 Aug 2025 – 24 May 2026, 20 teams).
- `data/raw/` will never be modified (AGENTS.md rule 1). Any cleaned subset is written to `data/derived/`.
- File has a UTF-8 BOM — read with `encoding="utf-8-sig"`.
- Dates are dd/mm/yyyy — parse with `dayfirst=True`.

## Analysis table

The analysis keeps exactly **7 columns** (count corrected per `mistakes.md`, Issue 1; the script will assert `len(keep) == 7`):

`HomeTeam`, `AwayTeam`, `FTHG`, `FTAG`, `FTR`, `HST`, `AST`

The cleaned table is written to `data/derived/matches_core.csv`. Row count is printed after loading and after any filter/drop, with the reason (AGENTS.md rule 2). Expect 380 rows throughout — no filters are planned.

## Analyses

1. **Outcome shares (descriptive only).** Counts and percentages of home wins (H), draws (D), away wins (A) from `FTR`. No chi-square goodness-of-fit against equal thirds — removed because its null hypothesis does not test home superiority (see `mistakes.md`, Issue 2).
2. **Average goals.** Mean of `FTHG` and `FTAG`, plus the mean per-match difference `d = FTHG − FTAG` with a **two-sided 95% confidence interval**.
3. **Average shots on target.** Mean of `HST` and `AST`, plus the mean of `HST − AST` with a **two-sided 95% confidence interval**.

**Confidence-interval convention (explicit):** all reported 95% confidence intervals are **two-sided** — the 2.5th and 97.5th percentiles of the sampling distribution, i.e. mean ± 1.96 × SE. They bound the plausible values of the mean home-minus-away difference in either direction.

## Statistical tests

### Primary test — paired t-test on goal differences

- One-sample t-test on `d = FTHG − FTAG` per match. H₀: mean difference = 0; two-sided by default for the CI, with the one-sided alternative (home > away) reported as the hypothesis test.
- Pairing is correct: each match contributes one home and one away observation under the same conditions.
- Reports: t statistic, df = 379, p-value, mean difference with **two-sided 95% CI**, Cohen's d (paired).
- Same procedure for shots on target (`HST − AST`).

**Assumptions of the primary test (AGENTS.md rule 7):**

- *Independence of differences* — **known limitation:** the same 20 teams appear in ~38 matches each, so match outcomes share team-level factors and are not strictly independent. Consequence: standard errors (and hence p-values) may be somewhat optimistic. Mitigation: every team plays an equal home/away schedule, which removes team-strength confounding from the *mean* home-minus-away difference. The limitation is stated in the write-up; no causal claim is made either way.
- *Approximate normality of differences* — goals are small discrete integers, so exact normality is doubtful; with n = 380 the t-test is robust to moderate non-normality (CLT). Verified via histogram (Step: Visualisations) and the Wilcoxon companion test below.
- *No missing values* in the analysed columns — asserted before testing.

### Companion robustness test — Wilcoxon signed-rank

- Non-parametric test on the same paired differences (goals and shots on target). Milder assumption: differences symmetric around the median under H₀.
- If the t-test and Wilcoxon disagree in conclusion at α = 0.05, both are reported and the write-up says "I am not sure" rather than choosing the convenient result (AGENTS.md rule 6).

### Secondary check — exact binomial test on decided matches

- Among matches with a winner (draws excluded): H₀: P(home win) = 0.5 vs alternative P(home win) > 0.5. This directly tests whether home teams win more often than away teams — no equal-thirds null involved (Issue 2 corrected).
- Secondary because it discards draw information; the paired goal test uses all 380 matches.
- *Assumption:* independence of decided matches — same clustering limitation as above, flagged.

All test output (statistics, p-values, two-sided 95% CIs, effect sizes) is exported to `results/test_results.csv` by the named script (AGENTS.md rule 3).

## Visualisations

Saved as PNG in `results/`:

1. **Bar chart** of H/D/A counts with percentage labels (descriptive).
2. **Two-panel grouped bar chart** — mean goals home vs away; mean shots on target home vs away.
3. **Histogram of `FTHG − FTAG`** — direction of the effect; doubles as the normality check for the primary test.
4. **Side-by-side boxplots of `HST` and `AST`**.

Charts illustrate only; every number in the write-up cites its source file in `results/` and the script that produced it (rule 3).

## Analysis choices (AGENTS.md rule 4)

- Paired within-match tests rather than two independent samples.
- Paired t-test as **primary**; Wilcoxon as distributional companion; binomial as secondary win-share check. Chi-square GOF against equal thirds is **not** used.
- Two-sided 95% CIs throughout; one-sided p-values reported only for the directional hypothesis tests.
- Full-season aggregate only; no by-team or by-month splits unless added as a clearly labelled extension.
- `Avg*` odds columns are not used (market data out of scope for the main question).
- Random seed fixed at 42 for any resampling (AGENTS.md rule 5); no model calls planned — any model call will be logged with prompt, output and model name.
- Any additional choice made during the work will be listed here.

## Findings that would contradict the hypothesis

- Away teams score **more** goals on average than home teams (`FTAG` mean > `FTHG` mean), or mean `FTHG − FTAG` CI lies entirely below 0.
- Away teams have **more** shots on target on average (`AST` mean > `HST` mean).
- Differences point in the hypothesised direction but are **not statistically significant** (p ≥ 0.05) — no evidence of home advantage in 2025/26; absence of evidence is not evidence of absence.
- P(home win | decided match) not significantly above 0.5, or home wins not the most frequent outcome.
- t-test and Wilcoxon disagreeing on significance — an inconsistent pattern reported with "I am not sure".

## Independent verification

1. **Results provenance (AGENTS.md rule 3):** every reported number comes from a file in `results/`, produced by `src/analysis_home_advantage.py`; the write-up cites the file and script for each figure.
2. **Second implementation:** recount H/D/A and recompute mean goals and mean shots on target with an independent method (shell `awk` directly on the CSV vs the pandas pipeline). Numbers must match exactly; discrepancies are recorded in `mistakes.md` (rule 8).
3. **Row-count audit (AGENTS.md rule 2):** after every filter, merge or drop, print the number of rows and the reason; final n = 380 confirmed.
4. **Sensitivity checks:**
   - Re-run primary tests excluding the 5 most extreme |difference| matches; direction of conclusions should be unchanged.
   - Confirm no missing values in the 7 kept columns before testing.
5. **Reproducibility (AGENTS.md rule 5):** seed = 42 fixed; model calls logged if any occur.
6. **Mistake log (AGENTS.md rule 8):** errors found during verification and corrections are recorded in `mistakes.md`.

## Assumptions to verify (AGENTS.md rule 7)

- Statistical methods used, each explained in plain language in the write-up: paired t-test (primary), Wilcoxon signed-rank (companion), exact binomial test (secondary), descriptive statistics with two-sided 95% CIs and Cohen's d.
- *Independence/clustering by team:* flagged as a limitation (see Statistical tests).
- *Normality of paired differences:* checked via histogram; Wilcoxon companion guards against violation.
- *Data integrity:* each fixture appears exactly once; complete 380-match double round-robin (20 × 19).
- *No missing/placeholder values* in the analysed columns.

## Revision history

- **v1 (initial):** included chi-square GOF against equal thirds; stated "six columns" for a seven-column list.
- **v2 (this version):** chi-square GOF removed; paired t-test promoted to primary with two-sided 95% CIs; exact binomial demoted to secondary; column list corrected to 7 with a code assertion; independence limitation expanded. Corrections per `mistakes.md`. Research question and dataset unchanged.

## Out of scope (for now)

- Betting odds and market efficiency.
- Referee effects, team-level clustered inference, or half-season splits — possible extensions, only added with an updated plan.
