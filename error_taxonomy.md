# Error taxonomy v1

**Scope:** classify one documented agent error by the main observable failure, not by severity, detection source or presumed model intention. Defined during the 6 December pre-submission revision using the seven original documented errors. The class definitions are fixed for this version; add a new class only after review. A human reviewer should resolve ambiguous classifications. The original descriptions and evidence are retained in [error_analysis.md](error_analysis.md), [mistakes.md](mistakes.md) and [the autonomous mistake log](results/autonomous/agent_mistakes.md).

## Controlled categories

| ID | Parent / primary category | Definition | Example | Non-example / boundary |
|---|---|---|---|---|
| A1 | Analytical/data / specification | A stated or implemented selection, variable or count does not match the approved data specification. | Six columns stated while seven are listed. | Counting a correctly selected table after adding a derived field (A2). |
| A2 | Analytical/data / data-state awareness | A fact about raw data is confused with a fact about a transformed object. | 133 in-memory columns reported as 132-column raw schema. | A misspelled field name in explanatory text only (P2). |
| A3 | Analytical/data / statistical reporting | A statistical quantity, method or interpretation is labelled or explained incorrectly. | One-sided interval called two-sided; statistic from one alternative shown beside another. | An untested methodological concern, such as a dependence assumption, is not automatically an error. |
| P1 | Execution/process / ineffective verification | A purported check cannot detect the failure it is meant to detect, or lacks its required independent reference. | `assert raw_hash_after == raw_hash_after`. | A valid check that detects a problem but does not correct it. |
| P2 | Execution/process / output or technical inconsistency | Explanations, names or process claims are wrong or contradict observable artefacts, outside A1-A3. | `ppe_diff` in a log referring to `ppg_diff`; contradictory chart claims. | Different correctly documented Python environments (P3). |
| P3 | Execution/process / environment mismatch | Execution differs from the declared interpreter, dependencies or reproducibility protocol. | Autonomous analysis used Anaconda instead of the locked project environment. | Small floating-point drift after an explicitly documented environment change, without a failed requirement. |
| U1 | Other / unclear | There is insufficient evidence to assign an observable failure to one category above. | A result is reported wrong, but no output or cause can be examined. | Any confirmed error fitting A1-A3 or P1-P3. |

Decision rule: classify the most direct observable defect. A1 is specification, A2 is data state, A3 is statistical meaning. Use P1 for invalid verification itself, P3 for an actual environment mismatch, and P2 for remaining technical or output inconsistencies. Use U1 when evidence is inadequate. A wrong check can have high severity even if it did not alter a number.

## Application to the original seven errors

Severity is an assessment of potential consequence (low / medium / high), not a taxonomy label. Status records the current correction separately. These assignments classify the recorded failures; they do not prove an internal reasoning cause. See the detailed error analysis for detection and attribution.

| # | Observable failure | Primary category | Potential severity | Status and verification | Prevention |
|---:|---|---|---|---|---|
| 1 | Six fields stated, seven listed | A1 | Medium | Corrected in plan v2; list-length assertion present | Check exact field names as well as count; validate schema |
| 2 | One-sided binomial CI labelled two-sided | A3 | High | Corrected two-sided CI; both variants previously recomputed by OpenCode | Compute CI using the intended alternative; verify label and endpoints |
| 3 | Hash compared to itself | P1 | High | QC hash comparison implemented and baseline rerun passed; new checker rejects altered synthetic copies | Compare to fixed prior checksum; negative test only on temporary file |
| 4 | `ppe_diff` description typo | P2 | Low | Active script and JSON text now say `ppg_diff`; baseline preserves earlier typo | Check that log identifiers match actual field names |
| 5 | 133 derived columns presented as raw | A2 | Medium | Raw 132 and derived 133 recorded separately; earlier recount confirmed | Capture schema before transformation |
| 6 | Anaconda rather than declared environment | P3 | High | Historical mismatch retained; dependencies locked; 6 December baseline reproduced; fresh-machine test outstanding | Use locked environment; record interpreter and versions |
| 7 | Wilcoxon statistic and p-value sidedness mismatch | A3 | High | Both rank sums now separately labelled in active script and CSV; historical draft retained; revised local rerun pending | Verify both alternatives and check live result schema |

## Separate December inspection errors

| Error from [revision-stage record](evidence/revision_stage_mistakes.md) | Category | Severity | Status |
|---|---|---|---|
| Claimed normal Git commits erase earlier versions | P2 | Medium | Corrected: parent commits remain; history rewriting can affect reachability |
| Claimed charts both regenerated and not regenerated | P2 | Medium | Corrected by baseline execution logs showing four chart writes |

The original seven are not expanded retrospectively. December errors and their evidence are separate. The taxonomy is a small human-reviewable draft applied to existing records; no independent labelling study or OpenCode classification reliability experiment has been performed.
