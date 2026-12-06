---
name: checking-results
description: Checks numerical results and reporting for the home-advantage project. Use when asked to verify, audit, reproduce, check a statistic, review a result file, or prepare a submission. Protect raw data, compare against the approved plan, identify discrepancies and stop on failed checks.
---

# Checking results

Work only in this project. The author decides what to approve. Start with read-only checks; request approval before any writes or reruns. This procedure is for an approved model and environment under the course data rules. Do not send raw rows or personal information to unapproved services. Do not read unrelated files or credentials.

## Steps

1. Read the root `plan.md` and `AGENTS.md` to identify the approved estimand, tests, sidedness and constraints. For autonomous results, use `results/autonomous/findings.md` for the separate historical choices; do not amend the original plan retrospectively.
2. Read the relevant sections of `data/README.md` (columns and ontology) and `error_taxonomy.md` only as needed. Check that the selected fields, units and domain rules match the question. Record the original commit and the interpreter and dependency versions. The recorded raw SHA-256 is in the verification summary; never replace the expected hash with a freshly computed one merely to pass a check.
3. Run `uv run --frozen python src/check_submission.py --self-test` from the project root. Confirm it rejects corrupted synthetic files and results. Then, only in the authorised local environment, run `uv run --frozen python src/check_submission.py`. It checks the fixed raw checksum, schema and fixture rules, independently recomputes selected statistics and reads the actual generated CSV/JSON files. The checker uses Python arithmetic and SciPy; it is not a new independent human verification. Its temporary negative tests must reject altered copies and leave the source hash unchanged.
4. If reproduction is requested, propose `uv run --frozen python src/validate_revision.py` (or `--record` if the author approves new evidence files). This runs the four scripts in an isolated copy and compares generated outputs with stored outputs, using absolute tolerance 1e-12 or relative tolerance 1e-9 for full-precision values. Stop if a script fails. Do not overwrite any historical output. Review meaningful differences separately from formatting or numerical drift.
5. For written conclusions, check the exact file and statistic. Verify one- vs two-sided Wilcoxon rank sums, p-values, CI methods, effect-size labels and tie handling. The normal-approximation CI differs from the Student-t interval; the exact binomial CI must use the intended alternative. Numerical agreement does not establish independence, source-data accuracy or causal validity. Treat club clustering as partial, and the market binomial test as an approximation. Do not claim a one-season trend.
6. List any choices outside `plan.md`; distinguish original autonomous choices from new changes. Use one primary error label from `error_taxonomy.md` per discrepancy, separate severity and status, and cite the file/line or test output. If evidence is insufficient, use U1 (unclear); never invent history. Ask the author to approve any corrections; record genuine new errors separately from historical ones.

## Stop conditions

Stop on changed checksum, schema/domain failure, missing files, unapproved writes, incompatible environment, unexpected numerical differences or unclear methods. Report the failed check and evidence. Do not suppress failures or adjust tolerances simply to pass. If the model or data permissions are unclear, stop before reading the raw data. Never claim that human verification or external factual validation was performed unless actual evidence exists.

## Required output

- Scope and baseline (commit, checksum, environment).
- Checks executed, exit status, actual comparison results, and output path(s).
- Discrepancies: file, expected/observed, one error category, severity and status.
- Limitations and remaining human decisions.
- Final raw checksum and whether the working tree changed.

Example: `A3 | results/test_results.csv, goals Wilcoxon row | expected two-sided min(T+,T-), observed one-sided T+ | high | unresolved; verify alternatives before approving a fix`.

The skill must be loaded and tested in a fresh OpenCode session before its agent behaviour can be described as verified. The synthetic checker tests are evidence only of the underlying executable routine.
