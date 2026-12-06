# Pre-submission revision record — 6 December 2026

The original supervised and autonomous OpenCode analyses and their historical mistake records remain the basis of the project. The committed baseline is `5081cc8fac1950596f1d2ba7a4474e170e64f415`. The original dataset and the author's completed Excel workbook are not part of this revision package and must remain unchanged.

## Provenance and scope

- Original OpenCode analysis and cross-check: see the historical report provenance and mistake logs. The recorded baseline reproduction on 6 December ran all four scripts with the locked local environment; 16 of 18 generated files were byte-identical and two numerically equivalent. The independent computation returned 45 direct agreements and two reconciled estimator-convention differences. See [verification summary](verification_summary.md) and preserved baseline logs.
- Human verification: the project author performed the Excel computations; the original attribution and workbook are retained. External fixture checks were not undertaken.
- OpenCode made some reporting changes before the usage limit was reached. The latest uploaded archive already contained split Wilcoxon statistics, the `ppg_diff` correction, and a sensitivity tie-candidate output. Its exact interrupted session history has not been recovered.
- ChatGPT-assisted pre-submission work used code, documentation and aggregate outputs, without opening the raw match dataset or Excel workbook. It clarified statistical interpretation and reporting, added a taxonomy and ontology, introduced a read-only checker, prepared the reusable OpenCode skill and simplified submission navigation. The revised report and reflection are generated from their Markdown sources. These changes do not constitute a new original analysis or autonomous OpenCode run.

## New verification and limits

The checker was tested using invented fixtures, including intentional checksum, data-rule and result-file failures. The synthetic supervised integration test exercised a 380-match fixture structure and chart generation. See [self-test](checker_self_test.txt), [integration test](checker_integration_test.txt) and [stored aggregate comparison](stored_aggregate_comparison.txt). The actual revised pipeline must be validated locally with `uv run --frozen python src/validate_revision.py --record`; this creates new execution evidence and does not replace stored outputs. Synthetic tests are not evidence of actual-data reproduction. A fresh-machine test remains outstanding.

The skill follows the format described in the course Knowledge for Agents slides (pp. 38–46) and [OpenCode skill documentation](https://opencode.ai/docs/skills/). It has not been invoked or tested in an actual OpenCode session following the usage-limit interruption. No missing original transcripts, prompts or session logs have been reconstructed. The original model/session metadata remain documented assertions where message-level evidence is missing.

The new taxonomy, data ontology and checking procedure implement the lecture's fixed labels, explicit relationships and testable rules, and on-demand skill instructions. The report distinguishes prompt, context and harness engineering. The author should review the final first-person reflection before submission.

## Preservation and publication

The earlier original Git commit, historical error records, original workbook and baseline reproduction logs remain available. No original Git history was rewritten. New or corrected active materials are distinguished from the baseline by this dated record. The raw SHA-256 must remain `3e3a8352f9ada6789c508d6ca184424421fed56a30400904a4a327c583407e62`.

The workbook metadata and historical logs contain personal identifiers/local paths; original evidence was not silently redacted. Keep the repository private while reviewing access, and ensure the instructor has access. Raw-data redistribution permission is unconfirmed: check the source terms before publication; removing a file from the latest commit does not remove its earlier Git history. Confirm the submission author name and final reflection. External source accuracy was not independently verified.
