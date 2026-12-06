# Home Advantage in the 2025/26 Premier League

**A supervised and an autonomous AI analysis of the same dataset, with an independent verification audit.**

**Author:** Andrei Fedorov · **Prepared for:** Business Analytics course submission · **Date:** 16 November 2026 (repository package prepared December 2026)

**Final report:** [`final_report_submission.md`](final_report_submission.md) · [`final_report_submission.pdf`](final_report_submission.pdf)

---

## Research question and main result

**Question:** *Is home advantage still significant in the 2025/26 Premier League, and how is it reflected in match performance?*

**Main result:** Yes — home advantage was statistically detectable, but **small**. Home teams scored **+0.3026 goals per match** more than away teams (95% CI 0.1398 to 0.4655; paired t = 3.6424, two-sided p = 0.000308; Cohen's d = 0.1869). They won **162 of 380 matches (42.63%)** and **162 of 276 decided matches (58.70%)** (exact binomial two-sided p = 0.004581; 95% CI for the win share 0.5264 to 0.6456). The effect also appears in shots on target (+0.6316 per match, two-sided p = 0.000214) and survives the planned sensitivity check that drops the five largest goal differences.

All values above are stored in `results/goals_summary.csv`, `results/outcome_counts.csv`, `results/test_results.csv` and `results/sensitivity_summary.csv`, produced by `src/analysis_home_advantage.py`. The autonomous run independently reproduces the shared core numbers; the comparison is in `results/analysis_comparison.md`.

**Design caveat:** this is an observational analysis of one season. The result is an **association**, not evidence that playing at home *causes* better performance. No causal claim is made.

---

## What this repository contains

This is not a single analysis pipeline. It is a **comparison of two workflows plus an audit trail**:

1. A **supervised** analysis, written and run against an approved research plan (`plan.md`).
2. An **autonomous** analysis, run in a separate fresh session without access to that plan, the mistake log, or the existing results.
3. A **verification layer**: a second implementation of the core statistics with hand-coded formulae, shell recounts, a cross-run comparison, and two mistake logs.
4. The final report, a consolidated error analysis, and a one-page reflection.

> **Important:** the Python scripts in `src/` are **deterministic analysis programs, not LLM agents**. No language model is called when they run. "Agent code" here means the code that the AI coding agent **OpenCode** wrote and executed under the two workflows described below; the agentic part of the project is the process that produced and checked that code, not the runtime of the scripts.

---

## OpenCode and the two workflows

[OpenCode](https://opencode.ai) is an AI coding agent: it can read and edit repository files, run shell commands, inspect outputs, and work across a session. It was used here as the analyst's coding environment, not as a source of statistical authority.

### Supervised workflow

- The author wrote and approved `AGENTS.md` (operating rules) and `plan.md` (research protocol, version 2) **before** the analysis was implemented.
- OpenCode implemented the plan in `src/analysis_home_advantage.py`: load and validate the data, descriptive statistics, paired t-test (primary), Wilcoxon signed-rank (companion), exact binomial test (secondary), sensitivity analysis, and four charts.
- The author checked specific claims independently (row count, team count, home-win count, and later the headline mean goal difference) and reviewed the output. Errors found during this workflow are in `mistakes.md`.
- The plan fixed the seven analysis columns, the two-sided confidence-interval convention, the seed (42), and the rule that no causal claim may be made.

### Autonomous workflow

- A **separate OpenCode session** was given the research question and the dataset but **not** `plan.md`, `mistakes.md`, or the existing `results/` directory.
- It chose its own primary endpoint (goal difference), used two-sided tests throughout, added team-level paired tests, a cluster-robust Poisson model, a bootstrap interval, a market benchmark, and its own robustness checks. It wrote `src/autonomous/01_qc_data.py`, `src/autonomous/02_analysis_home_advantage.py`, `results/autonomous/findings.md`, and its own mistake log.
- Its purpose was to test how much of the result depended on the author's plan, and to expose failure modes that a single supervised run would hide.

### Model provenance

According to the provenance table in the final report (§3.4), both original analyses ran in OpenCode on **GLM-5.3-Flash Free**; the later independent review, report revisions and verification ran on **DeepSeek V4.1 Flash Free**. The two analyses were separate sessions but **not independent models**. Their agreement is therefore consistency evidence, not cross-model validation. The exact backend weights served by free-tier aliases are not recorded; see the report's limitations section.

---

## Roles of the main files

| Path | Role |
|---|---|
| `AGENTS.md` | Operating rules for the AI agent: never modify `data/raw/`; print row counts after every filter/drop; every number must come from `results/`; follow `plan.md`; fix seeds and log model calls; no unsupported causal claims; explain methods and assumptions; record mistakes. |
| `plan.md` | The approved research protocol (version 2). Contains the question, hypothesis, data rules, the seven-column analysis table, the tests, the confidence-interval convention, assumptions, sensitivity checks, and the revision history. |
| `data/README.md` | Dataset documentation: source, 380 matches × 132 columns, column groups, missingness, and known quirks (UTF-8 BOM, `dd/mm/yyyy` dates). |
| `data/raw/premier_league_2025_26.csv` | The **read-only** raw dataset. Never modified; MD5 `e7cf36c12c5d48d02c66516b36b3b417` was checked before and after the autonomous run. |
| `data/derived/matches_core.csv` | The seven-column analysis table produced by `src/analysis_home_advantage.py`. Derived, not raw. |
| `src/analysis_home_advantage.py` | Supervised analysis (S1): descriptives, tests, sensitivity analysis, charts. |
| `src/autonomous/01_qc_data.py` | Autonomous QC (S2): rows, teams, date parsing, home/away balance, missingness, duplicates, raw-file hash. |
| `src/autonomous/02_analysis_home_advantage.py` | Autonomous analysis (S3): its own tests, models, robustness checks, and outputs. |
| `src/verification_independent.py` | Independent recomputation (S4): hand-coded t, binomial, Clopper–Pearson, Wilcoxon and cluster-robust Poisson calculations, **without scipy or statsmodels**. |
| `results/*.csv`, `results/*.png` | Supervised numerical outputs and charts. |
| `results/autonomous/` | Autonomous outputs: QC summary, full statistical log, per-team table, performance variables, robustness table, findings, console log, and the agent's mistake log. |
| `results/verification/` | Independent verification report, JSON, shell (`awk`) checks, and console log. |
| `results/analysis_comparison.md` | Side-by-side comparison of the supervised and autonomous runs, including the sidedness audit. |
| `mistakes.md` | Supervised-run and report mistakes, with corrections and attribution. |
| `results/autonomous/agent_mistakes.md` | The autonomous agent's own mistake log. |
| `error_analysis.md` | Consolidated analysis of the **seven documented errors**, their detection, correction, and evidence limits. |
| `reflection_one_page.md` | One-page reflection on the project and on prompt, context and harness engineering. |
| `final_report_submission.md` / `.pdf` | The final report. The PDF is the submission copy; the Markdown is the editable source. |
| `final_report.md`, `final_report_v2.md` | Earlier drafts, retained at the repository root for audit and excluded from the submission ZIP by `.gitattributes`. They are **not** the final report and still contain superseded wording (notably the old Wilcoxon explanation in `final_report.md`). |

---

## Directory structure

```text
my-analysis/
├── README.md                        # this file
├── AGENTS.md                        # agent operating rules
├── plan.md                          # approved research protocol (v2)
├── pyproject.toml                   # declared Python dependencies
├── uv.lock                          # locked dependency versions
├── .python-version                  # Python 3.13
├── .gitignore
├── .gitattributes                   # keeps earlier drafts out of the submission ZIP
│
├── data/
│   ├── README.md                    # dataset documentation
│   ├── raw/
│   │   └── premier_league_2025_26.csv   # read-only, 380 matches × 132 columns
│   └── derived/
│       └── matches_core.csv         # 7-column analysis table
│
├── src/
│   ├── analysis_home_advantage.py   # S1: supervised analysis
│   ├── verification_independent.py  # S4: independent recomputation
│   ├── autonomous/
│   │   ├── 01_qc_data.py            # S2: autonomous QC
│   │   └── 02_analysis_home_advantage.py  # S3: autonomous analysis
│   └── my_analysis/
│       └── __init__.py              # unused package stub from `uv init`
│
├── results/
│   ├── outcome_counts.csv
│   ├── goals_summary.csv
│   ├── sots_summary.csv
│   ├── test_results.csv
│   ├── sensitivity_summary.csv
│   ├── sensitivity_excluded_matches.csv
│   ├── chart1_outcome_counts.png
│   ├── chart2_means_goals_sot.png
│   ├── chart3_goal_diff_histogram.png
│   ├── chart4_sot_boxplots.png
│   ├── analysis_comparison.md
│   ├── autonomous/
│   │   ├── qc_summary.json
│   │   ├── analysis_results.json
│   │   ├── per_team_home_away.csv
│   │   ├── performance_variables.csv
│   │   ├── robustness_summary.csv
│   │   ├── findings.md
│   │   ├── agent_mistakes.md
│   │   └── run_02_console.log
│   └── verification/
│       ├── independent_verification.md
│       ├── independent_verification.json
│       ├── awk_checks.txt
│       └── run_console.log
│
├── final_report_submission.md       # final report source
├── final_report_submission.pdf      # final report PDF
├── final_report.md                  # earlier draft (v1)
├── final_report_v2.md               # earlier draft (v2)
├── mistakes.md                      # supervised/report mistake log
├── error_analysis.md                # consolidated error analysis
├── reflection_one_page.md           # one-page reflection
└── github_readiness_audit.md        # submission-readiness audit
```

---

## Reproducing the analyses

### Prerequisites

- **Python 3.13** (the repository pins `3.13` in `.python-version`; the recorded runs used Python 3.13.9).
- **uv** (recorded with uv 0.13.7). Install from <https://docs.astral.sh/uv/> if it is not already available.
- A macOS or Linux shell. No API key, account, or network service is needed to run the analysis scripts; the raw CSV is included in the repository.
- About 300 MB of disk space for the virtual environment.
- The scripts use relative paths. **Run every command from the repository root.**

### Setup

```bash
git clone <repository-url>
cd my-analysis
uv sync --frozen
```

`uv sync --frozen` installs the exact versions in `uv.lock` into `.venv/`. The environment recorded for the supervised run was Python 3.13.9, pandas 3.1.1, scipy 1.18.1, statsmodels 0.15.0, numpy 2.5.4 and matplotlib 3.11.2.

### Exact commands

```bash
# 1. Supervised analysis: descriptives, tests, sensitivity analysis, four charts
uv run python src/analysis_home_advantage.py

# 2. Autonomous data QC
uv run python src/autonomous/01_qc_data.py

# 3. Autonomous analysis: its own tests, models and robustness checks
uv run python src/autonomous/02_analysis_home_advantage.py

# 4. Independent recomputation without scipy/statsmodels
uv run python src/verification_independent.py
```

> **These commands overwrite files.** They rewrite `data/derived/matches_core.csv`, the CSV/JSON outputs, the PNG charts and the console logs under `results/`. Commit or copy the repository first if you need to preserve the submitted outputs. `data/raw/` is only read, never written.

### Expected checkpoints

A successful supervised run prints `[rows] loaded from data/raw (read-only): 380` and the same 380 rows after selecting the seven analysis columns. It writes H = 162, D = 104, A = 114; mean goals 1.5263 vs 1.2237; mean goal difference +0.3026, 95% CI [0.1398, 0.4655]; paired t = 3.6424, two-sided p = 0.000308. The verification script ends with `[summary] 47 checks, 2 disagreements`; both disagreements are the uncorrected versus corrected cluster-robust standard error, and the corrected variant reproduces the stored value (see `results/verification/independent_verification.md`).

Small last-digit differences can occur if library versions differ. The **stored** results are the reference values, not a promise that every future environment reproduces every digit.

### Python environment discrepancy — read this before rerunning

The two analyses were not originally run in the same interpreter. This is documented as error 6 in `error_analysis.md` and in `results/autonomous/agent_mistakes.md` (#4).

| Run | Original command | Interpreter and versions | Declared in `pyproject.toml`? |
|---|---|---|---|
| Supervised (`src/analysis_home_advantage.py`) | `uv run python …` | Project `.venv`: Python 3.13.9, scipy 1.18.1, statsmodels 0.15.0 | Yes; `scipy` and `numpy` are now direct dependencies |
| Autonomous (`src/autonomous/01_qc_data.py`, `02_analysis_home_advantage.py`) | bare `python3 …` | Anaconda system interpreter `/opt/anaconda3/bin/python3`: Python 3.13.9, scipy 1.16.3, statsmodels 0.14.6 | **No** — statsmodels 0.14.6 is below the declared `>= 0.15.0` floor |

**What this means for reproduction.** If you follow the commands above with `uv run`, you will run **all four scripts in the declared environment** (scipy 1.18.1, statsmodels 0.15.0), including the autonomous scripts that were historically run under Anaconda. The stored autonomous outputs were produced with the older versions. The shared core statistics are documented as identical across both versions (t = 3.6424, two-sided p = 0.000308, Wilcoxon p = 0.000145, binomial p = 0.004581). A test rerun in the declared environment produced autonomous JSON that agreed to floating-point precision but not byte for byte (a few values differ around `1e-16`). Treat the stored files as the authoritative submitted outputs and a rerun as a consistency check.

**Dependency declaration.** `scipy` and `numpy` are imported directly by the analysis scripts. They are now declared as direct dependencies in `pyproject.toml` and pinned in `uv.lock` (`uv lock --check` passes). This was a first-commit preparation step and did not change any statistical algorithm, output, or result. The historical autonomous outputs were still produced with the older Anaconda versions noted above; re-running `uv sync --frozen` gives the declared environment.

### Verification commands

The independent script uses only the standard library plus NumPy:

```bash
uv run python src/verification_independent.py
```

The shell checks in `results/verification/awk_checks.txt` can be reproduced directly. Two examples:

```bash
# Outcome counts: H/D/A over 380 data rows
awk -F, 'NR>1 {c[$8]++} END {printf "H=%d D=%d A=%d total=%d\n", c["H"], c["D"], c["A"], NR-1}' data/raw/premier_league_2025_26.csv

# Headline mean goal difference, independent of Python
awk -F, 'NR>1 {sum += $6-$7; n++} END {printf "Matches: %d\nAverage home advantage: %.6f goals\n", n, sum/n}' data/raw/premier_league_2025_26.csv
```

Expected output: `H=162 D=104 A=114 total=380` and `Matches: 380` / `Average home advantage: 0.302632 goals`.

---

## What is reproducible deterministically — and what is not

| Deterministically reproducible | Not deterministically reproducible |
|---|---|
| The four Python scripts, given `data/raw/premier_league_2025_26.csv` and a compatible environment. | The **agentic process**: the plan drafting, code generation, method selection, error discovery, and prose in `results/autonomous/findings.md` and the report. |
| All descriptive statistics, test statistics, p-values, confidence intervals, effect sizes, sensitivity results, and charts — subject to the environment caveat above. | The exact model outputs and reasoning of the OpenCode sessions. The model identifiers and session IDs are recorded in report §3.4, but the sessions cannot be replayed from this repository alone. |
| The independent verification script and the `awk` recounts. | The autonomous run's exact **methodological choices** (they were the agent's, not the plan's); a new autonomous run would legitimately choose differently. |
| Seeds: 42 (supervised; unused because the supervised analysis does no resampling) and 202526 (autonomous bootstrap). | Any claim that the **raw data are correct** against an external league source. Internal consistency is checked; external validation has not been done. |

The key distinction: **the numbers are produced by deterministic scripts; the workflow that wrote and checked those scripts is not deterministic.** Re-running the scripts reproduces the arithmetic, not the agent's judgement.

On 6 December 2026 all four scripts were rerun from a temporary copy of `data/`, `src/` and `results/` using the project `.venv` (Python 3.13.9, scipy 1.18.1, statsmodels 0.15.0). The supervised CSV outputs and the verification JSON were identical; the autonomous JSON agreed to floating-point precision (a few p-values and coefficients differed in the last digit, around 1e-16). This is a reproducibility check **in the declared environment, not a fresh-machine test**: it reused the existing `.venv`, macOS and the included data. A clean clone on a new machine remains untested.

---

## Reports, error records and reflection

- **Final report:** `final_report_submission.md` (source) and `final_report_submission.pdf` (23-page submission copy).
- **Consolidated error analysis:** `error_analysis.md` — the seven documented errors, detection, correction, and evidence limits.
- **Primary mistake logs:** `mistakes.md` (supervised run and report) and `results/autonomous/agent_mistakes.md` (autonomous run).
- **Cross-run comparison:** `results/analysis_comparison.md`.
- **Independent verification:** `results/verification/independent_verification.md`, `.json`, `awk_checks.txt`, and `run_console.log`.
- **One-page reflection:** `reflection_one_page.md`.
- **Readiness audit:** `github_readiness_audit.md`.

The earlier drafts `final_report.md` and `final_report_v2.md` are retained at the root for audit; `.gitattributes` marks them `export-ignore`, so they are **excluded from the submission ZIP** produced by `git archive`. The **final** document is `final_report_submission.*`; where drafts differ, the final report and `mistakes.md` control. Moving the drafts into a subfolder was avoided because the final report and `mistakes.md` refer to them by their root filename.

---

## Data source, download and publication decision

The raw data are English Premier League 2025/26 match results, match statistics and odds from **Football-Data.co.uk** (`data/raw/premier_league_2025_26.csv`; division `E0`; full documentation in `data/README.md`).

**Download:** open <https://www.football-data.co.uk/englandm.php>, select the 2025/26 season, download the **`E0` CSV**, and save it as `data/raw/premier_league_2025_26.csv`. The site's usual direct path is `https://www.football-data.co.uk/mmz4281/2526/E0.csv`, but use the landing page if the direct link redirects. Verify the MD5 `e7cf36c12c5d48d02c66516b36b3b417` before rerunning.

**Source and attribution.** The dataset is published by [Football-Data.co.uk](https://www.football-data.co.uk/), English Premier League 2025/26, division `E0`. Original landing page: <https://www.football-data.co.uk/englandm.php>. Direct file path: <https://www.football-data.co.uk/mmz4281/2526/E0.csv>. Football-Data.co.uk is credited as the source here, in `data/README.md`, and in the final report.

**Redistribution status.** The raw CSV is included in this repository at the author's decision so that the analysis is reproducible. **Redistribution permission has not been independently confirmed.** Attribution to Football-Data.co.uk, and free academic access, do **not** by themselves grant permission to redistribute the file. Before making the repository public, either confirm that Football-Data.co.uk's terms permit redistribution or remove the raw CSV from the public copy and rely on the download instructions above. The dataset contains no personal data; the repository also has no `LICENSE` file.

---

## Known limitations

- The raw dataset has been checked for internal consistency but **not** validated against an official external source. A systematic data error would survive every check in this repository.
- The dataset's public-redistribution status is unresolved; see "Data source, download and publication decision" above and `data/README.md`. The raw CSV may need to be removed from a public repository.
- The historical autonomous outputs were produced outside the declared environment (Anaconda); `scipy` and `numpy` are now declared, but no fresh-machine run has been tested.
- The two analyses share a model family, a dataset, a toolchain and a workflow, so their agreement is **consistency evidence, not proof of accuracy**.
- No human has independently recomputed the inferential statistics; the author's independent checks cover counts and the headline mean, and the remaining recomputation is AI-written code (report §3.5).
- `results/analysis_comparison.md` §1.1 and the v1 draft `final_report.md` still contain the superseded "different scipy reporting convention" explanation of the Wilcoxon statistics; the correction is in the final report, `mistakes.md`, and error 7 of `error_analysis.md`. The historical files were not edited.
- No causal claim is made anywhere. Home advantage is an association in one season's data.
