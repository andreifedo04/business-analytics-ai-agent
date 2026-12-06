# Home advantage in the 2025/26 Premier League

**20595 Business Analytics | Individual AI Project | Andrei Fedorenciuc**  
Original analysis: 15-16 November 2026. Pre-submission revision: 6 December 2026.

## Research question and main result

*Is home advantage still significant in the 2025/26 Premier League, and how is it reflected in match performance?* The original question is preserved in [plan.md](plan.md). The single-season dataset cannot establish historical persistence or change.

Across 380 matches, the mean home-minus-away goal difference was **+0.3026** (paired t = 3.6424, two-sided p = 0.000308, supervised normal-approximation 95% CI [0.1398, 0.4655], paired Cohen's d = 0.1869). Home teams won 162 matches, with 104 draws and 114 away wins. The shots-on-target difference was +0.6316; the goal difference after the planned five-match exclusion was +0.2960. These figures come from [goals_summary.csv](results/goals_summary.csv), [test_results.csv](results/test_results.csv), [outcome_counts.csv](results/outcome_counts.csv) and [sensitivity_summary.csv](results/sensitivity_summary.csv).

The observed association is positive, with a small standardised effect. The reported inference depends on the test assumptions: matches share clubs, and club-level clustering in the autonomous extension does not remove all dependence. The design is observational and supports no causal or historical-trend claim.

## Submission and evidence

| File | Purpose |
|---|---|
| [Final report (PDF)](final_report_submission.pdf) · [Editable source](final_report_submission.md) | Analysis, reflection on the agent and verification audit |
| [Error analysis](error_analysis.md) · [Error taxonomy](error_taxonomy.md) | Seven original errors, detection, correction, evidence and prevention |
| [One-page reflection](reflection_one_page.pdf) · [Markdown](reflection_one_page.md) | Author's reflection; read alongside the dated revision record |
| [Workflow comparison](results/analysis_comparison.md) | Supervised vs autonomous results and choices |
| [Verification summary](evidence/verification_summary.md) · [Excel workbook](evidence/human_verification.xlsx) | Baseline reproduction and human primary-test recomputation |
| [Revision record](evidence/revision_record.md) · [New checker tests](evidence/checker_self_test.txt) | Dated pre-submission work and its limitations |
| [Data dictionary and ontology](data/README.md) · [Verification skill](.opencode/skills/checking-results/SKILL.md) | Domain definitions, executable invariants and reusable checking procedure |

## Two workflows, one dataset

**Supervised:** the author approved the research plan and checked OpenCode's steps. The script runs descriptives, paired tests on goals and shots on target, a binomial check among decided matches, a sensitivity exclusion and four charts.

**Autonomous:** a fresh OpenCode session was given the question and dataset without the supervised plan, mistakes or results. It chose team-level comparisons, a club-clustered Poisson model, bootstrap intervals, an approximate betting-market benchmark and further robustness checks. Choices are recorded in [the autonomous findings](results/autonomous/findings.md). The market benchmark uses heterogeneous match probabilities averaged into an ordinary binomial approximation; failure to reject is not equivalence.

Both original analyses used GLM-5.3-Flash Free; the later review and independent implementation used DeepSeek V4.1 Flash Free, according to the recorded session metadata. Original full conversation transcripts are not included. Different specifications and historical Python environments prevent attributing every difference exclusively to autonomy. The Python scripts are deterministic computations, not language-model agents. OpenCode is the harness; the agentic workflow is the production and checking of those scripts.

## Reproduction (from repository root)

Python 3.13 and `uv` are required. Obtain the exact raw file as described in [data/README.md](data/README.md), retaining the original bytes. Do not edit `data/raw/`. The SHA-256 recorded on 6 December is:

```text
3e3a8352f9ada6789c508d6ca184424421fed56a30400904a4a327c583407e62
```

```bash
uv sync --frozen
uv run --frozen python src/validate_revision.py
```

The second command checks the live results, runs all four analysis scripts in a temporary local copy, checks regenerated results and compares all 19 expected outputs, without replacing the existing repository results. Use `--record` to create a new `evidence/final_validation/` directory; it refuses to overwrite a previous record. To run only the read-only live check, use `uv run --frozen python src/check_submission.py`. A synthetic-only test is available with `--self-test`.

For explicit execution order in a disposable copy:

```bash
uv run --frozen python src/analysis_home_advantage.py
uv run --frozen python src/autonomous/01_qc_data.py
uv run --frozen python src/autonomous/02_analysis_home_advantage.py
uv run --frozen python src/verification_independent.py
```

These four commands write generated outputs in that copy, not historical console captures. The original autonomous run used Anaconda rather than the declared environment. The locked-environment baseline was reproduced locally; fresh-machine installation has not been tested.

## Verification and limitations

- Original OpenCode independent calculation: 45/47 direct agreements; two reconciled by the finite-sample correction to the cluster-robust variance (multiply SE by the square root).
- 6 December baseline: all four scripts completed; 16 of 18 generated files were byte-identical and two numerically equivalent. [Preserved logs](evidence/baseline_reproduction/) document that baseline, before later reporting revisions.
- Human: the author personally reproduced the primary paired t-test in Excel with formula guidance. All 14 reported quantities agreed, including both confidence-interval conventions and the built-in paired test.
- Later checking improvements: the new checker passes synthetic positive and negative tests; a local revised rerun and live OpenCode skill test are distinct activities and are not assumed to have passed.

The project cannot establish the factual accuracy of every raw fixture, validate shared assumptions through numerical agreement alone, or resolve all methodological concerns. External fixture checks were not undertaken. The source is Football-Data.co.uk; redistribution permission is unconfirmed. Keep the repository private unless permission is confirmed, and ensure the instructor has access. The original raw CSV, workbook and logs are preserved locally. Review personal metadata before publication. Earlier drafts and the readiness audit are historical, not authoritative; the submission files above are the active account.
