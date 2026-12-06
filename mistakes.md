# Mistakes and Corrections Log

Per AGENTS.md rule 8: this file records identified mistakes and their corrections for this project.

## Initial Data Verification

**Date:** 15 November 2026

**Context:** The initial data inspection (by OpenCode) reported that `data/raw/premier_league_2025_26.csv` contains 380 matches and 20 teams. The user independently re-checked these claims using Terminal on their Mac (read-only shell commands: `wc -l`, `cut`, `sort -u`).

**Results:**

| Check | Expected (OpenCode's report) | User's independent result | Status |
|---|---|---|---|
| Total data rows | 380 | 380 | Confirmed |
| Unique home teams | 20 | 20 | Confirmed |
| Unique away teams | 20 | 20 | Confirmed |

All three checks matched OpenCode's initial report. No discrepancies were found.

**Follow-up verification — home-win count (15 November 2026):**

- **Claim:** OpenCode reported 162 home wins in the 2025/26 Premier League dataset (`results/outcome_counts.csv`, produced by `src/analysis_home_advantage.py`).
- **Verification method:** The user independently used Terminal on their Mac to count rows where the `FTR` column equals `H`.
- **Command:**
  ```bash
  awk -F, 'NR>1 && $8=="H" {n++} END {print n+0}' data/raw/premier_league_2025_26.csv
  ```
- **Result:** 162 home wins.
- **Conclusion:** The independent calculation matched OpenCode's result. No discrepancy was found.

**Limitation:** These checks confirm only the row count and the number of distinct teams. They do **not** establish that the entire dataset is error-free — remaining unverified aspects include date consistency, odds values, missing-value structure across bookmaker columns, and statistical outliers, which are subject to the verification steps in `plan.md`.

## Home-Advantage Analysis Plan Review (15 November 2026)

Two issues were identified while reviewing OpenCode's proposed home-advantage analysis plan.

### Issue 1 — Column-count inconsistency (confirmed error)

**What happened:** In Step 0 of the proposed plan, OpenCode stated that **six** columns were needed, but then listed **seven**: `HomeTeam`, `AwayTeam`, `FTHG`, `FTAG`, `FTR`, `HST`, `AST`.

**Why it is a mistake:** The stated count (6) does not match the actual list (7). It is a careless enumeration error.

**How it was identified:** The user counted the listed column names individually and compared the tally against the stated number — a direct, independent check of a self-consistency claim.

**Classification:** **Confirmed error** — factually wrong as stated, independent of interpretation.

**How to avoid similar errors:**
- When stating a count of listed items, count them explicitly (one per line, or programmatically) before asserting the total.
- Prefer making claims machine-checkable: e.g. in code, assert `len(cols) == len(list_of_names)`.
- Treat any "number + list" pair in generated text as needing the same independent verification as analysis results (AGENTS.md rule 3 applies to prose numbers, not just statistics).

### Issue 2 — Chi-square goodness-of-fit against equal thirds (methodological concern, not an error)

**What happened:** The proposed plan included a chi-square goodness-of-fit test comparing the frequencies of home wins, draws and away wins against equal probabilities of 33.3% each.

**Why it is questionable:** The test is mathematically valid and its assumptions (expected cell counts ≥ 5) hold, but its **null hypothesis** — "home wins, draws and away wins each occur one-third of the time" — does not directly test the research question, which is whether **home teams outperform away teams**. Rejection of that null could be driven entirely by the proportion of draws being unusually high or low, with home and away win shares exactly equal. So a significant result would not establish home advantage, and a non-significant result would not rule it out.

**How it was identified:** The user compared the test's null hypothesis against the research question and observed the mismatch.

**Classification:** **Methodological concern** — the proposed test is not factually wrong, but it is not the best instrument for the question. Per AGENTS.md rule 6, this is stated as an uncertainty/limitation rather than an error.

**More appropriate primary test:** An **exact binomial test** on decided matches only (excluding draws): whether P(home win | match has a winner) > 0.5 directly tests whether home teams win more often than away teams. The chi-square GOF may still be reported as a secondary, descriptive check of the full H/D/A distribution, but the binomial test (together with the paired tests on goals and shots on target) carries the inferential weight for the home-advantage claim. The corresponding entry in `plan.md` already lists the binomial test alongside the chi-square; in the eventual write-up the binomial will be presented as primary for the win-share comparison.

**Status:** Plan not yet executed; both corrections are incorporated before any code is written. No other files modified.

## Binomial confidence-interval labelling error (15 November 2026) — confirmed error

**What happened:** The first run of `src/analysis_home_advantage.py` (Part 2) reported the exact binomial test's 95% confidence interval for the home-win proportion (162 wins / 276 decided matches) as **[0.5359, 1.0000]**, labelled as a **two-sided** exact (Clopper–Pearson) interval.

**Why it is a mistake:** That interval is actually **one-sided** (a 95% lower confidence bound only; the upper limit is trivially 1.0). It was incorrectly labelled as two-sided in `results/test_results.csv` and in the printed output.

**Cause:** In `scipy.stats`, `binomtest(...).proportion_ci()` returns an interval whose sidedness follows the **test object's `alternative` argument**. The interval was computed from a `binomtest` object created with `alternative="greater"`, so the "confidence interval" silently inherited the one-sided alternative. The code comment even said "exact (Clopper-Pearson)" while missing the sidedness mismatch.

**Verification method:** The incorrect interval was identified during an **external review of the AI output**. OpenCode subsequently recalculated both interval variants explicitly in a separate check, confirming:

- two-sided exact 95% CI: **[0.5264, 0.6456]** (the corrected value, now in `results/test_results.csv`)
- one-sided 95% CI (lower bound only): [0.5359, 1.0000] — the value originally mislabelled.

**Attribution correction (15 November 2026):** an earlier version of this entry stated that the user independently recalculated the interval in Terminal. That attribution was wrong — the user did **not** personally calculate this interval; the error was caught by external review and the corrected interval was verified by OpenCode. (The user's separate, documented Terminal checks in this file — row count, team counts, and the 162 home-win count — are unaffected by this correction.)

**Correction applied:**
- `src/analysis_home_advantage.py` now computes the two-sided CI from a **two-sided** `binomtest` object (`binom_two = stats.binomtest(k, n, p=0.5)`) and computes the one-sided interval separately, clearly labelled "(lower bound only)" in the output and in the `note` column of `results/test_results.csv`.
- `results/test_results.csv` regenerated with the corrected two-sided CI [0.5264, 0.6456]; p-values were unaffected (one-sided p = 0.00229, two-sided p = 0.004581 — both were already correctly labelled).

**Impact on the main conclusion:** None. The corrected two-sided interval [0.5264, 0.6456] still excludes 0.5 entirely, so the binomial test's conclusion — home teams win significantly more than 50% of decided matches — is unchanged. If anything, the corrected interval is more informative (it now bounds the proportion from both sides instead of using the trivial upper limit 1.0).

**Lesson:** A confidence interval's sidedness is inherited from the test object it is computed from; always construct the interval from a test object whose `alternative` matches the interval you intend to report, and independently verify interval endpoints (as done here) rather than trusting the label in library output.

## Wilcoxon statistic reporting error (16 November 2026) — confirmed error

**What happened:** The first draft of the final report (`final_report.md`, 15 Nov 2026) reported the two runs' Wilcoxon statistics as W = 24051 (supervised) and W = 14175 (autonomous) and explained the difference as *"different scipy reporting conventions for the same test"* (§1.5.3) and *"purely through scipy's reporting convention for the same test"* (§3.3). The results table (§1.5.2) also printed the supervised **one-sided** statistic (24051, produced with `alternative="greater"`) next to a **two-sided** p-value.

**Why it is a mistake:** The difference is not a library-version or reporting convention. `scipy.stats.wilcoxon` returns the sum of ranks of positive differences (T⁺) when `alternative="greater"`, and `min(T⁺, T⁻)` when the test is two-sided. Both numbers come from the *same* scipy version on the *same* data. The draft therefore (a) gave a wrong causal explanation for a numerical difference, and (b) committed the same sidedness mismatch that the report claimed to have eliminated by its "two-sided everywhere" audit. The stored p-values were always correct; the defect was in which statistic was printed and in the explanation given for the difference.

**How it was identified:** During the independent review of the draft report (16 Nov 2026), the reviewer recomputed the rank sums from the data and re-ran `scipy.stats.wilcoxon` under both `alternative` settings on the project interpreter (scipy 1.18.1).

**Verification evidence:**
- `src/verification_independent.py` → `results/verification/independent_verification.md`: for goal difference, 104 zeros dropped, **T⁺ = 24051**, **T⁻ = 14175**, two-sided statistic 14175, normal-approximation p = 0.000145 (stored: 0.000145).
- Same file, shots on target: 43 zeros dropped, **T⁺ = 35183**, **T⁻ = 21770**, two-sided statistic 21770, p = 0.000167 (stored: 0.000167).
- Direct reproduction on scipy 1.18.1: `wilcoxon(d, alternative="greater").statistic = 24051`; `wilcoxon(d).statistic = 14175` — same version, different `alternative`.

**Correction applied (report v2):** the Wilcoxon rows now report the **two-sided** statistic (14175 for goals, 21770 for shots on target), with T⁺ labelled explicitly wherever the one-sided statistic is meant; the explanation now attributes the difference to the `alternative` argument, not to a scipy version convention. `results/test_results.csv` was **not** modified — its `p_one_sided` / `p_two_sided` columns were always correct, and its `statistic` column correctly stores the one-sided T⁺ (24051 / 35183) for the one-sided test that script ran; the two-sided values are stored in `results/autonomous/analysis_results.json` (goals) and recomputed in `results/verification/independent_verification.json` (both endpoints).

**Impact on conclusions:** none. No p-value, confidence interval, mean or conclusion changes; the correction concerns which statistic is displayed and how the discrepancy is explained.

**Lesson:** A plausible-sounding explanation for a numerical difference ("the library changed its convention") is itself a claim that needs verification. Recompute the quantity under both settings before attributing a difference to the toolchain — and when two runs use different `alternative` arguments, compare only like with like.
