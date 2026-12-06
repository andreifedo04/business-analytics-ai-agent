# Home advantage in the 2025/26 Premier League

**20595 Business Analytics | Individual AI Project**  
Andrei Fedorenciuc

## 1. Research question and analytical design

> Is home advantage still significant in the 2025/26 Premier League, and how is it reflected in match performance?

The original hypothesis in `plan.md` is that home teams score more goals and have more shots on target than away teams. The question is examined using one completed season of observational data. Because earlier seasons are not included, the word “still” cannot be tested as a historical trend. The analysis estimates an association, not the causal effect of playing at home.

**Main finding.** Home teams scored an average of **0.303 more goals per match** (paired t = 3.6424, two-sided p = 0.000308, Cohen's d = 0.1869). This is a positive but modest standardised difference, conditional on the statistical assumptions. The two original OpenCode workflows agree on the headline calculation; that agreement is not by itself validation.

### Dataset and quality control

| Property | Description |
|---|---|
| Source | Football-Data.co.uk, English Premier League (E0), 2025/26 |
| Observations | 380 matches, 20 clubs; 19 home and 19 away fixtures per club |
| Raw schema | 132 columns; 133 only after a derived date field is added |
| Supervised inputs | HomeTeam, AwayTeam, FTHG, FTAG, FTR, HST, AST |
| Quality checks | No duplicate fixtures or missing core values; match result agrees with scoreline; raw checksum unchanged in the baseline rerun |

### Two analytical workflows

| Supervised workflow | Autonomous workflow |
|---|---|
| Approved research plan; step-by-step human review | Fresh OpenCode session; agent chose additional methods without the supervised plan or prior results, as documented |
| Paired tests, win-share test, five-match sensitivity analysis and charts | Same core calculation plus team-level comparisons, clustered Poisson regression, bootstrap intervals and robustness checks |

The supervised primary calculation uses match-level differences d = home goals − away goals, with t = mean(d) / [SD(d) / √n]. Shots on target are a second pre-specified endpoint. Wilcoxon signed-rank tests examine non-zero paired differences; an exact binomial test compares home and away wins among decided matches. The supervised analysis reports directional and two-sided p-values; the comparison below uses two-sided values consistently.

**Traceability:** `plan.md`, `data/README.md`, `src/analysis_home_advantage.py`, `src/autonomous/01_qc_data.py`, `src/autonomous/02_analysis_home_advantage.py`.

<div class="page-break"></div>

## 2. Supervised results

| Measure | Home | Away | Home − away |
|---|---:|---:|---:|
| Goals per match | 1.5263 | 1.2237 | +0.3026 |
| Shots on target per match | 4.5026 | 3.8711 | +0.6316 |

![Match outcome counts](results/chart1_outcome_counts.png){width=67%}

*Figure 1. Home wins: 162 (42.63%); draws: 104 (27.37%); away wins: 114 (30.00%). Source: `results/outcome_counts.csv`.*

| Test | Statistic | Two-sided p | Effect / 95% CI |
|---|---:|---:|---|
| Paired t: goals | 3.6424 | 0.000308 | d = 0.1869; [0.1398, 0.4655] |
| Wilcoxon: goals | 14175 | 0.000145 | — |
| Paired t: shots on target | 3.7376 | 0.000214 | d = 0.1917; [0.3004, 0.9628] |
| Wilcoxon: shots on target | 21770 | 0.000167 | — |
| Binomial: home wins, decided games | 162/276 | 0.004581 | 58.70%; [0.5264, 0.6456] |

The t-test intervals are two-sided normal approximations; the win-share interval is exact Clopper–Pearson. The Wilcoxon statistic is the smaller rank sum for the two-sided test. The one-sided positive rank sums are 24051 (goals) and 35183 (shots on target); zeros are dropped (104 and 43 respectively). These quantities are now stored separately in `results/test_results.csv`.

The two paired t-tests remain below a Bonferroni-adjusted threshold of 0.025 for the two endpoints. Their standardised effect sizes are small. Match dependence limits the interpretation of all nominal p-values.

**Sensitivity:** removing the five largest absolute goal differences gives mean +0.2960 (n = 375, two-sided p = 0.000249, 95% CI [0.1392, 0.4528]). Two matches have |GD| = 5 and six have |GD| = 4; the remaining three slots are assigned alphabetically by home then away team. This tie-break is reproducible but arbitrary.

**Sources:** `results/goals_summary.csv`, `results/sots_summary.csv`, `results/test_results.csv`, `results/sensitivity_summary.csv` and `results/sensitivity_tie_candidates.csv`.

<div class="page-break"></div>

## 3. Autonomous analysis and robustness

![Mean goals and shots on target](results/chart2_means_goals_sot.png){width=88%}

*Figure 2. Home teams recorded higher mean goals and shots on target. Source: supervised summary CSVs.*

| Autonomous extension | Result |
|---|---|
| Primary one-sample t-test on goal differences | +0.3026; p = 0.000308; t-based CI [0.1393, 0.4660] |
| Percentile bootstrap (10,000 resamples) | 95% CI [0.1395, 0.4632] |
| Club-level home vs away points per game | 1.5526 vs 1.1737; difference +0.379; p = 0.000628 |
| Poisson GLM, standard errors clustered by club | IRR 1.247; 95% CI [1.106, 1.407]; p = 0.000319 |
| Negative-binomial robustness fit | IRR 1.247; p = 0.000385 |
| First / second half of season | Mean goal difference +0.347 / +0.258 |
| Excluding promoted-club fixtures | +0.254 (n = 272) |
| Excluding all matches with abs(GD) ≥ 4 | +0.309 (n = 372) |

Fifteen of 20 clubs recorded higher home than away points per game; four reversed the pattern and one was level. Home teams also recorded more shots (+2.68), more corners (+0.79) and fewer yellow cards (about −0.42). The half-time goal difference was +0.195, roughly two-thirds of the full-time difference. These are exploratory or descriptive findings, not separate confirmatory tests or evidence of causal mechanisms.

**Market benchmark.** The average opening-odds implied home-win probability after proportional de-vigging was 43.68%, compared with 42.63% observed. The ordinary binomial comparison gave p = 0.717. Because individual match probabilities differ, this is an approximation to a Poisson-binomial comparison; failure to reject does not establish equivalence or market calibration. It is not external verification of the fixtures.

The extensions change the estimand or method but reuse the same matches. Club-level comparisons and clustering by club do not eliminate every dependency, including that between opponents within a match. The unadjusted Poisson IRR also re-expresses the ratio of mean goals.

**Sources:** `results/autonomous/analysis_results.json`, `performance_variables.csv`, `robustness_summary.csv` and `per_team_home_away.csv` in the same directory.

<div class="page-break"></div>

## 4. Agent comparison and error analysis

Both original analysis sessions used GLM-5.3-Flash Free according to recorded model metadata; the subsequent review and independent implementation used DeepSeek V4.1 Flash Free. The supervised workflow was narrower and easier to monitor. The autonomous run added useful analytical breadth but also more choices to audit. Different prompts and historical Python environments mean that these differences cannot be attributed solely to autonomy. Original message-level transcripts are not included; missing conversations have not been reconstructed.

### Seven documented original errors

| Error | Detection and correction |
|---|---|
| 1. Six columns stated, seven listed | Author counted the fields; corrected list and length assertion. |
| 2. One-sided binomial CI labelled two-sided | External review identified the mismatch; corrected exact interval to [0.5264, 0.6456]. |
| 3. Hash compared with itself | Agent logged the tautology; corrected comparison against the earlier QC hash. |
| 4. `ppe_diff` typo | Agent logged the typo; active script and stored description now use `ppg_diff`. |
| 5. Raw column count reported as 133 | Cross-run review found derived-date column; raw and derived counts now separate. |
| 6. Python environment mismatch | Execution-log review found Anaconda instead of project environment; dependencies locked and baseline reproduced. |
| 7. Wilcoxon statistic/p-value mismatch | Independent review recomputed both alternatives; separate statistic fields now used. |

The errors did not change the correctly calculated headline mean or p-value, but errors 2 and 7 misrepresented statistical quantities and error 3 undermined the integrity safeguard. The evidence varies: some errors were observed by people, others are documented by the agent or later review. The detailed record in `error_analysis.md` preserves attribution, corrections and remaining limitations; `mistakes.md` and `results/autonomous/agent_mistakes.md` preserve the historical logs.

### Applying course concepts

- **Prompt engineering:** `AGENTS.md` provides standing rules on raw-data protection, approved methods and reporting choices. A rule is guidance, not proof of enforcement.
- **Context engineering:** the research plan, data dictionary and mistake logs retain relevant knowledge across sessions. A short standing prompt and on-demand skill reduce unnecessary context.
- **Harness engineering:** OpenCode combines tool calls, Python execution, planning, approvals and checks. The invalid hash assertion illustrates why successful execution must not substitute for meaningful validation.

The December revision adds a fixed error taxonomy (`error_taxonomy.md`), a lightweight data ontology (`data/README.md`) and the `checking-results` skill in `.opencode/skills/`. The ontology turns relationships and invariants into testable checks; the taxonomy separates failure type from severity and correction status. The new skill is designed to retrieve only relevant instructions when checking results. Its live OpenCode behaviour has not been tested.

<div class="page-break"></div>

## 5. Verification evidence

Verification is organised into separate layers. Agreement between computations, validity of assumptions and factual accuracy of input data are different questions.

### Human verification

The author checked the original row count, team counts and home-win count in Terminal and reproduced the mean goal difference (+0.302632). On 6 December, the author personally recomputed the primary paired t-test in Excel using formula guidance. The workbook contains the calculation of match differences, the manual t-test and the built-in paired `T.TEST` cross-check.

| Quantity | Excel result |
|---|---:|
| n / degrees of freedom | 380 / 379 |
| Mean / sample SD | 0.30263158 / 1.61963331 |
| Standard error / t | 0.08308544 / 3.64241430 |
| Two-sided p / built-in paired-test p | 0.00030767 / 0.00030767 |
| t critical value | 1.96624297 |
| Student-t 95% CI | [0.13926543, 0.46599773] |
| Normal-approximation 95% CI | [0.13978413, 0.46547903] |
| Paired Cohen's d | 0.18685191 |

All 14 reported quantities agreed with the computational baseline to displayed precision. Both CI conventions were reproduced. The human check covers primary inferential arithmetic, not all secondary models or the independence assumption. Evidence: `evidence/human_verification.xlsx` and `evidence/verification_summary.md`.

### AI-assisted computational verification

The separate AI-written implementation (`src/verification_independent.py`) reported **45 direct agreements out of 47 checks**. Two differences in the clustered Poisson model were reconciled: the uncorrected SE (0.0598) and p (0.000220) become 0.0614 and 0.000319 with the finite-sample correction. The correction factor multiplies the covariance estimate; its square root multiplies the SE. Independent code is not independent human judgement, and hard-coded expected values do not verify live result files.

### Reproduction and integrity

The 6 December baseline rerun used Python 3.13.9 and locked NumPy, pandas, SciPy, statsmodels and matplotlib versions. All four scripts returned exit code 0; 16 of 18 generated files were byte-identical and the other two were numerically equivalent (absolute tolerance 10⁻¹² or relative 10⁻⁹). Original outputs and logs were preserved. The raw SHA-256 remained unchanged:

`3e3a8352f9ada6789c508d6ca184424421fed56a30400904a4a327c583407e62`

The later read-only checker compares live results with recalculated quantities and passed synthetic positive and negative tests, including deliberately altered temporary data/results. These tests are not evidence of an actual-data rerun. The revised pipeline requires local validation; see `evidence/revision_record.md` and `evidence/final_validation/` if a new run is recorded.

<div class="page-break"></div>

## 6. Limitations, conclusion and reproduction

### Limits of the analysis

- Matches share clubs and may be statistically dependent. The match-level t-test treats differences as independent; large sample size does not solve this issue. Cluster-robust inference with 20 clubs remains approximate and does not model all dependencies.
- The dataset covers one season only. It cannot establish persistence, historical change, or a causal home-field mechanism. The estimated effect is modest despite the small reported p-values.
- The signed-rank test drops zero differences and assumes symmetry under its null. SciPy's asymptotic calculation uses no continuity correction here, while the independent hand-coded normal approximation applies one; the small numerical difference is expected.
- The exploratory secondary tests share the same data and are not independent replications. The odds benchmark is approximate, and external fixture accuracy was not independently checked.
- Original full agent transcripts and a fresh-machine installation test are unavailable or outstanding. The new skill has not been tested in an actual OpenCode session. The December revisions are distinct from the original agent analyses.

### Conclusion

The 2025/26 data show a positive home-goal difference of approximately 0.30 per match, with a small standardised effect and a higher home-win share. The result remains positive under the reported sensitivity analyses. This supports a descriptive association and evidence against a zero mean under the stated assumptions, but not a causal or historical claim.

The project also demonstrates a practical distinction between AI-assisted analysis and verified analysis: two agent workflows produced consistent headline results, yet their outputs contained reporting and process errors. Human recomputation and the preserved execution record provide stronger evidence than agreement alone. The key lesson is to pair delegation with clear specifications, checks capable of failing and human review of consequential decisions.

### Repository guide

| Purpose | File |
|---|---|
| Reproduction instructions | `README.md` |
| Detailed errors and reflection | `error_analysis.md`; `reflection_one_page.pdf` |
| Comparison and provenance | `results/analysis_comparison.md`; `evidence/revision_record.md` |
| Human and baseline verification | `evidence/verification_summary.md`; `evidence/baseline_reproduction/` |
| Local revised-pipeline validation | `uv run --frozen python src/validate_revision.py --record` |

### Selected references

Football-Data.co.uk (2026). English Premier League 2025/26 results, statistics and odds. https://www.football-data.co.uk/englandm.php

Cameron, A. C. & Miller, D. L. (2015). A practitioner's guide to cluster-robust inference. *Journal of Human Resources*, 50(2), 317–372.

Cohen, J. (1988). *Statistical Power Analysis for the Behavioral Sciences* (2nd ed.). Lawrence Erlbaum.

Wilcoxon, F. (1945). Individual comparisons by ranking methods. *Biometrics Bulletin*, 1(6), 80–83.

Pandey, A. (2026). *Individual AI Project Brief*; *Knowledge for Agents: Taxonomies, Ontologies and Skills*. 20595 Business Analytics, Bocconi University. *Prompt, Context, Harness* workshop (course materials, 2026).
