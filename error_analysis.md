# Error analysis

**Project:** Home advantage in the 2025/26 Premier League — supervised and autonomous AI analyses
**Author:** Andrei Fedorenciuc
**Prepared:** December 2026
**Sources:** `mistakes.md`, `results/autonomous/agent_mistakes.md`, `final_report_submission.md` §2.1, `results/analysis_comparison.md`, `results/verification/independent_verification.md`, and the current repository files.

---

## 1. Scope and classification

This document analyses the **seven errors that the project records as confirmed**. They are not the only things that were questioned: `plan.md` and the report also discuss methodological concerns (for example, a proposed chi-square goodness-of-fit test whose null did not test home superiority) and limitations (for example, matches sharing clubs). Those are deliberately **not** counted as errors here. A methodological concern is a defensible choice that was challenged; a limitation is a property of the design or data that remains true. An error is something that was wrong and has a documented correction; a correction may be incomplete in historical files, which is stated where it applies.

"Confirmed" in this project means **documented and corrected**, not "independently witnessed by a human". The evidence quality differs sharply across the seven, and that difference is reported below rather than smoothed over.

The seven errors, in the order used in the final report:

| # | Error in one line | Run / document | Detected by | Correction status |
|---|---|---|---|---|
| 1 | Plan said **6** analysis columns but listed **7** | `plan.md` (v1) | The author counted the list | Corrected in plan v2; code now asserts `len(KEEP) == 7` |
| 2 | Binomial 95% CI printed as **[0.5359, 1.0000]** and labelled two-sided; it was one-sided | `src/analysis_home_advantage.py`, `results/test_results.csv` | External review of the AI output | Corrected: two-sided exact CI **[0.5264, 0.6456]**; one-sided interval reported separately and labelled |
| 3 | Raw-file integrity check was `assert raw_hash_after == raw_hash_after` — a tautology | `src/autonomous/02_analysis_home_advantage.py` (first version) | The autonomous agent, during its own run | Rewritten to compare against the hash stored by the QC step; re-run passes |
| 4 | Log/description string used `ppe_diff` instead of `ppg_diff` | `src/autonomous/02_analysis_home_advantage.py` | The autonomous agent | Corrected in the script and stored JSON on 6 December 2026; the earlier log statement was premature (see §5) |
| 5 | `qc_summary.json` reported `n_columns: 133` as the raw file's column count; the true count is **132** | `src/autonomous/01_qc_data.py`, `results/autonomous/qc_summary.json` | Cross-run comparison; then independently checked with `csv.reader` | Script now records `n_columns_raw` = 132 and `n_columns_incl_derived` = 133; summary regenerated |
| 6 | Autonomous scripts ran under bare `python3` (Anaconda; scipy 1.16.3, statsmodels 0.14.6), not the declared environment (scipy 1.18.1, statsmodels 0.15.0) | Both autonomous scripts and their run logs | Cross-run comparison of cached command lines | Partially remediated: `scipy` and `numpy` are now declared in `pyproject.toml` and locked; the scripts still do not record their interpreter, and the historical outputs remain from the Anaconda run |
| 7 | An earlier report draft explained the different Wilcoxon statistics (24051 vs 14175) as a *scipy reporting convention*, and printed a one-sided statistic beside a two-sided p-value | `final_report.md` (v1 draft) | Independent review of the draft, 16 November 2026 | Final report and active CSV give the correctly labelled two-sided statistic and separate T+; v1 draft retained unchanged |

**None of the seven changed the correctly computed core p-values, point estimates, or the direction of the substantive conclusion.** Two did affect a reported statistical quantity: error 2's confidence interval was wrong for its stated interpretation, and error 7's statistic was printed beside a p-value from a different `alternative` setting. In both cases the correction leaves every substantive conclusion intact. The rest concern labels, counts, a safety check, a description string, the execution environment, or an explanatory claim.

---

## 2. Error 1 — Six columns stated, seven listed

### What happened

The first version of `plan.md` said the analysis needed **six** columns, then listed seven: `HomeTeam`, `AwayTeam`, `FTHG`, `FTAG`, `FTR`, `HST`, `AST`. The stated count and the actual list disagreed.

### How it was detected

The author counted the listed column names one by one and compared the total with the number in the sentence. This was a direct, independent check of a self-consistency claim — not a statistical test.

### Correction

`plan.md` version 2 states seven columns and requires the script to assert the count:

```python
KEEP = ["HomeTeam", "AwayTeam", "FTHG", "FTAG", "FTR", "HST", "AST"]
assert len(KEEP) == 7, "Analysis table must keep exactly 7 columns"
```

The assertion is in `src/analysis_home_advantage.py` and runs before any analysis. It catches the length of the list, not the correctness of column choices or a separate prose claim. The new checker tests the expected fields and actual result files.

### Evidence limitation

The pre-fix text of plan v1 is **not preserved as a separate file**. The evidence is the entry in `mistakes.md`, the revision history in `plan.md` (which records the v1 wording), and the current assertion. A reader cannot inspect the exact v1 document.

### Why it matters

The error is trivial in substance but representative: a number attached to a list in generated prose is still a factual claim. The fix converts a prose claim into a machine-checkable one, which is the general lesson.

---

## 3. Error 2 — A one-sided interval labelled as two-sided

### What happened

The first run of `src/analysis_home_advantage.py` reported the exact binomial 95% confidence interval for the home-win proportion (162 wins in 276 decided matches) as **[0.5359, 1.0000]** and labelled it a **two-sided** Clopper–Pearson interval. That interval is one-sided: it is a 95% lower bound only, with the upper limit trivially at 1.0.

### How it was detected

The mislabelled interval was found during an **external review of the AI output**. It was not found by the agent's own checks, and it was not found by the author's own calculation. OpenCode subsequently recomputed both interval variants explicitly:

- correct two-sided exact 95% CI: **[0.5264, 0.6456]**
- one-sided 95% interval (lower bound only): [0.5359, 1.0000]

The corrected two-sided value is now in `results/test_results.csv`; the one-sided value is reported separately in the `note` column and labelled "(lower bound only)".

### Correction

The cause is that `scipy.stats.binomtest(...).proportion_ci()` inherits the **sidedness of the test object** it is called on. The original interval was computed from an object created with `alternative="greater"`, so the interval silently inherited the one-sided alternative even though the label said two-sided. The script now builds two objects:

```python
binom = stats.binomtest(k_home, n_dec, p=0.5, alternative="greater")
binom_two = stats.binomtest(k_home, n_dec, p=0.5)
ci_prop = binom_two.proportion_ci(confidence_level=0.95)   # two-sided
ci_prop_one = binom.proportion_ci(confidence_level=0.95)  # one-sided, lower only
```

The p-values were unaffected: one-sided p = 0.00229, two-sided p = 0.004581. The corrected two-sided interval still excludes 0.5, so the conclusion — home teams win significantly more than half of decided matches — is unchanged.

### Evidence limitation

The external reviewer is **not identified** in the record, and the pre-fix version of `results/test_results.csv` is not preserved. The evidence is the documented wrong value and the current corrected file. The corrected interval was re-verified by OpenCode, the same AI lineage that produced the analysis; it was **not** independently recalculated by the author. This matters because the error is exactly the kind that a shared toolchain can reproduce.

### Why it matters

A confidence interval is not just two numbers; its **sidedness is part of its meaning**. The bug arose because the code trusted a library label rather than the object that generated the interval. Any reported interval should be constructed from a test object whose `alternative` matches the claimed interval.

---

## 4. Error 3 — A tautological integrity check

### What happened

In the first version of the autonomous analysis script, the final raw-file integrity check was written as:

```python
assert raw_hash_after == raw_hash_after
```

This compares a value with itself. It would pass even if `data/raw/` had been modified, so it provided no protection at all. It is worse than no check, because it creates false confidence.

### How it was detected

The autonomous agent identified the tautology during its own run and logged it in `results/autonomous/agent_mistakes.md` (#1). This is a self-caught logic error, not an externally detected one.

### Correction

The check now loads the before-analysis MD5 from `results/autonomous/qc_summary.json` and compares it with the current hash:

```python
raw_hash_after = hashlib.md5(RAW.read_bytes()).hexdigest()
qc_hash = json.loads((OUT / "qc_summary.json").read_text())["raw_file_md5"]
assert raw_hash_after == qc_hash, "RAW FILE MODIFIED - stop and investigate"
```

The corrected re-run passes; the raw file's MD5 is `e7cf36c12c5d48d02c66516b36b3b417` in both the QC summary and the analysis output.

### Evidence limitation

The buggy version is **not preserved**; there is no version-control history from the time of the run. The evidence is the agent's log plus the current, corrected code and the passing console log. No human independently witnessed the failing version. The log's claim that the check was rewritten is consistent with the current code, but the pre-fix state cannot be inspected.

### Why it matters

A safety check needs its own safety check. The general failure mode is a check that is syntactically present but semantically empty; it is not caught by running the pipeline, because the pipeline passes.

---

## 5. Error 4 — `ppe_diff` instead of `ppg_diff` (correction completed 6 December 2026)

### What happened

The autonomous script's description string referred to the key `ppg_diff` as `ppe_diff`. The recorded classification is cosmetic: no number depends on the string.

### How it was detected

The autonomous agent identified it and logged it in `results/autonomous/agent_mistakes.md` (#2). The log said it was corrected to `ppg_diff`.

### Correction — and the earlier residual inconsistency

The log recorded the correction, and the actual data key is `ppg_diff` (`src/autonomous/02_analysis_home_advantage.py` line 92). However, a **current-state check for this audit** found that the description string still said `ppe_diff`:

- `src/autonomous/02_analysis_home_advantage.py` line 289: `"per_team_home_away.csv; count(ppe_diff > 0)"`
- `results/autonomous/analysis_results.json` line 330: the same string in the stored statlog.

This was a **documentation-versus-code inconsistency**, not a new statistical error: the key used for computation was correct, and no output value changed. The log's statement that the typo was corrected was premature. **Both occurrences were corrected on 6 December 2026**; the description string now says `ppg_diff`. No numeric output changed.

### Evidence limitation

The error is only a string. The residual occurrence can be inspected in the baseline commit; the active script and JSON now use the corrected string, which makes this one of the easiest errors to verify — and it shows why "the log says it was fixed" is not the same as "the current code contains the fix".

### Why it matters

Cosmetic errors are low-stakes on their own, but an inaccurate correction claim is a provenance problem. If a mistake log says an item is resolved and it is not, a reader cannot use the log as a reliable checklist.

---

## 6. Error 5 — The 133-column metadata error

### What happened

`results/autonomous/qc_summary.json` reported `"n_columns": 133`, described as the raw file's column count. The raw CSV has **132** columns. The 133 was the in-memory DataFrame's width **after** a derived `DateParsed` column had been added, but before the summary was built.

### How it was detected

The discrepancy was found during the supervised-versus-autonomous comparison: `results/autonomous/findings.md` said 132, while `qc_summary.json` said 133. It was then independently verified with Python's `csv.reader`: **132 fields in the header and in all 380 data rows**. A read-only pandas load confirmed shape (380, 132) on load and (380, 133) after adding `DateParsed`.

### Correction

`src/autonomous/01_qc_data.py` now captures the raw column count **before** date parsing and records both quantities separately:

```python
n_columns_raw = int(df.shape[1])                 # 132
df["DateParsed"] = pd.to_datetime(...)
n_columns_incl_derived = int(df.shape[1])        # 133
```

`qc_summary.json` now contains `"n_columns_raw": 132` and `"n_columns_incl_derived": 133`. The QC script only was re-run; no statistical analysis was re-run, because no statistic depends on the column count.

### Evidence limitation

The pre-fix `qc_summary.json` is not preserved. The root cause is established by the current code comment, the independent `csv.reader` count, and the read-only pandas shape check. The independent count was performed by the AI assistant, not by the author; the same AI lineage wrote the original QC script. The 132 figure is also independently consistent with `data/README.md` and the raw header.

### Why it matters

File-level metadata should be recorded **before** the in-memory object is mutated. "132 raw columns" and "133 columns after adding a derived column" are both true statements about different objects; the error was labelling one as the other.

---

## 7. Error 6 — Two different Python environments

### What happened

The supervised analysis was executed with `uv run python`, inside the project virtual environment declared in `pyproject.toml` (Python 3.13.9; scipy 1.18.1, statsmodels 0.15.0). The autonomous scripts were executed with a bare `python3`, which resolved to the **Anaconda system interpreter** `/opt/anaconda3/bin/python3` (Python 3.13.9; scipy 1.16.3, statsmodels 0.14.6). That Anaconda environment is **not the environment declared in `pyproject.toml`**, and its statsmodels version is below the declared `>= 0.15.0` floor. `scipy` and `numpy` are now declared as direct dependencies, but the historical outputs were not regenerated.

### How it was detected

The discrepancy was identified during the cross-run comparison by inspecting the cached execution logs (the recorded command lines) on 15 November 2026. The output files themselves do not record which interpreter produced them; the command lines were the evidence.

### Correction

**No correction has been applied.** The issue is documented in `results/autonomous/agent_mistakes.md` (#4) and in the final report (§2.3, error 6). The recommended remediation — add `scipy` (and `numpy`) to `pyproject.toml`, run every script with `uv run`, and print the interpreter and library versions in each run's console log — is recorded but **not implemented**. This is the only one of the seven that remains an open reproducibility defect rather than a corrected one.

### Evidence limitation

The environment identification rests on cached command-line logs and the current PATH resolution, not on metadata written by the scripts. There is no per-run record of `sys.executable` or library versions. A reader today cannot reconstruct the exact historical Anaconda environment from this repository alone, although the versions are documented. The absence of a numerical discrepancy across the two scipy versions is reassuring but does not prove that every future rerun will agree.

### Why it matters

`pyproject.toml` describes the intended environment; it does not enforce the environment a caller actually uses. Reproducibility of "the same analysis" silently depends on which interpreter is invoked. This is a process error by the agent, not a property of the data.

---

## 8. Error 7 — A plausible but unverified explanation of the Wilcoxon statistics

### What happened

The first draft of the final report (`final_report.md`, 15 November 2026) reported the two runs' Wilcoxon statistics as **W = 24051** (supervised) and **W = 14175** (autonomous), and explained the difference as "different scipy reporting conventions for the same test" (§1.5.3) and "purely through scipy's reporting convention for the same test" (§3.3). The results table also printed the supervised **one-sided** statistic (24051, from `alternative="greater"`) next to a **two-sided** p-value.

### How it was detected

During the independent review of the draft (16 November 2026), the reviewer recomputed the rank sums from the data and re-ran `scipy.stats.wilcoxon` under both `alternative` settings on the project interpreter (scipy 1.18.1). The difference is not a library-version convention: `wilcoxon` returns the sum of ranks of positive differences (T⁺) when `alternative="greater"`, and `min(T⁺, T⁻)` when the test is two-sided. Both numbers come from the **same** scipy version on the **same** data.

The verification evidence is in `results/verification/independent_verification.md`:

- goals: 104 zeros dropped, **T⁺ = 24051**, **T⁻ = 14175**, two-sided statistic 14175, normal-approximation p = 0.000145 (stored: 0.000145);
- shots on target: 43 zeros dropped, **T⁺ = 35183**, **T⁻ = 21770**, two-sided statistic 21770, p = 0.000167 (stored: 0.000167);
- direct reproduction on scipy 1.18.1: `wilcoxon(d, alternative="greater").statistic = 24051`; `wilcoxon(d).statistic = 14175` — same version, different `alternative`.

### Correction

The final report (`final_report_submission.md`) reports the **two-sided** statistic (14175 for goals, 21770 for shots on target), labels T⁺ explicitly wherever the one-sided statistic is meant, and attributes the difference to the `alternative` argument rather than to a scipy version convention. The stored p-values and confidence intervals were always correct; the defect was in which statistic was displayed and in the explanation given for the difference.

The baseline CSV used a single `statistic` column alongside both p-values. On 6 December the supervised script and active CSV were revised to include `statistic_one_sided` and `statistic_two_sided`, plus explicit effect-size and CI labels. Goals use T⁺ = 24051 and min(T⁺, T⁻) = 14175; shots on target use 35183 and 21770. The original p-values and substantive findings are unchanged. The baseline commit retains the earlier reporting structure.

### Evidence limitation

This error has strong documentary evidence: the pre-fix draft `final_report.md`, the baseline commit, the corrected final report and the recomputation of both rank statistics. The earlier comparison explanation was superseded in the active `results/analysis_comparison.md` on 6 December. The draft stays historical, not authoritative. The brief prohibits editing raw data and requires approval of agent actions; preserving earlier scripts and outputs was a project-level historical-evidence choice, not a blanket prohibition in the brief.

### Why it matters

A plausible-sounding explanation for a numerical difference ("the library changed its convention") is itself a claim that needs verification. The number was right; the story about the number was wrong. Recompute under both settings before attributing a difference to the toolchain.

---

## 9. Cross-cutting evidence limitations

These apply to the analysis as a whole, not to one entry:

1. **No version-control history from the time of the work.** The project had no commits before this submission preparation. Pre-fix versions of the scripts and JSON files for errors 3, 4, 5 and 6 cannot be inspected. Errors 1 and 7 have preserved pre-fix documents (plan v1 wording in the revision history; `final_report.md`); error 2 has a documented wrong value but not a preserved pre-fix CSV.
2. **Attribution is uneven.** Error 1 was found by the author; error 2 by an unidentified external reviewer; errors 3–6 by the autonomous agent's own logging or by the cross-run comparison; error 7 by an AI review of the draft. "Confirmed" here means documented and corrected, not independently witnessed by a human.
3. **AI verification is independent code, not an independent author.** The independent recomputation in `src/verification_independent.py` avoids scipy and statsmodels, but it was written by the same AI agent lineage within the same OpenCode workflow. It can catch implementation mistakes; it cannot catch a shared misreading of what a column means.
4. **Human verification is limited to the primary test and earlier counts.** The author completed the Excel recomputation on 6 December (mean, SD, SE, t, df, p, both CIs and d; see `evidence/verification_summary.md`). Secondary statistics are still AI-verified; the primary check is human-executed with formula guidance, and does not establish external data accuracy or statistical validity.
5. **The raw data were checked for internal consistency, not external correctness.** `FTR` matches the sign of `FTHG − FTAG` in all 380 rows, and the MD5 is stable, but no official league source was used to confirm the scores. A systematic error such as swapped home/away scores would pass every check here and reverse the conclusion.
6. **Active reporting corrections are applied; historical drafts remain.** Error 4 is corrected in the active script and JSON; error 7 is corrected in the active report, comparison and CSV. Original drafts and logs retain the previous wording. The revised pipeline still requires local re-execution to verify the updated outputs.
7. **The environment defect (error 6) is partly remediated.** Dependencies are declared and locked. The 6 December baseline execution reproduced all four scripts in the lock-matching environment. `src/validate_revision.py` records the interpreter and dependencies for a revised local rerun. The original autonomous run still used Anaconda, and a fresh-machine installation has not been tested.

---

## 10. What this analysis does not claim

- It does **not** claim that the seven errors are the only errors the project could contain. They are the errors that were detected and documented. Undetected errors, especially shared data-reading errors, remain possible.
- It does **not** claim that the corrections were all independently verified by a human. The evidence is documentary and, for several entries, generated by the same agent lineage.
- It does **not** claim that the two analyses are independent replications. They share the dataset, the model family, the libraries and the workflow. Their numerical agreement is consistency evidence, not proof.
- It does **not** treat methodological concerns or limitations as errors. The chi-square concern, the one-sided-versus-two-sided convention, the normal-approximation intervals, the Wilcoxon zero handling, the de-vig method, and the 20-cluster caveat are discussed in the final report as concerns or limitations, not counted here.

---

## 11. Fixed error taxonomy and prevention

The revised taxonomy is defined in [error_taxonomy.md](error_taxonomy.md), with one primary category per original error, definitions, examples and non-examples. Severity and status are separate fields; observed failure type is not proof of an internal model cause. The two December inspection errors are recorded separately in `evidence/revision_stage_mistakes.md` and use the same taxonomy.

The new `checking-results` skill points to the plan, data ontology and taxonomy rather than putting the entire checking routine in the standing prompt. Its underlying checker tests the recorded SHA-256 against a fixed baseline and compares recomputed values with live result files, not only hard-coded expected values. In synthetic self-tests, changes to a temporary file or to a result must be rejected. This addresses the original tautology (error 3) and the reporting inconsistencies (errors 1, 2, 5 and 7). The actual OpenCode skill loading and repeated use remain untested. See `evidence/revision_record.md`.

## 12. Source map

| Claim in this document | Source |
|---|---|
| Error 1 wording and correction | `mistakes.md`, "Issue 1"; `plan.md` revision history; `src/analysis_home_advantage.py` |
| Error 2 wrong and corrected intervals | `mistakes.md`, "Binomial confidence-interval labelling error"; `results/test_results.csv`; `src/analysis_home_advantage.py` |
| Error 3 tautology and rewrite | `results/autonomous/agent_mistakes.md` #1; `src/autonomous/02_analysis_home_advantage.py` |
| Error 4 typo and residual string | `results/autonomous/agent_mistakes.md` #2; `src/autonomous/02_analysis_home_advantage.py` line 289; `results/autonomous/analysis_results.json` |
| Error 5 column count | `results/autonomous/agent_mistakes.md` #3; `results/autonomous/qc_summary.json`; `src/autonomous/01_qc_data.py` |
| Error 6 environment discrepancy | `results/autonomous/agent_mistakes.md` #4; `final_report_submission.md` §2.3 |
| Error 7 Wilcoxon explanation | `mistakes.md`, "Wilcoxon statistic reporting error"; `final_report.md`; `final_report_submission.md` §1.5.2; `results/verification/independent_verification.md` |
| 47 checks, 2 reconciled disagreements | `results/verification/independent_verification.md`, `.json`; `results/verification/run_console.log` |
| Author's counts and headline mean | `mistakes.md`; `final_report_submission.md` §3.1; `results/verification/awk_checks.txt` |
