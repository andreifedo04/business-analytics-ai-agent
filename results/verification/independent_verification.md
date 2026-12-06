# Independent recomputation of the home-advantage results

**Date:** 16 November 2026  
**Performed by:** the AI assistant (OpenCode) — not the author.  
**Script:** `src/verification_independent.py`  
**Output:** `results/verification/independent_verification.json`  
**Input:** `data/raw/premier_league_2025_26.csv` (read-only; MD5 unchanged)

No `scipy` or `statsmodels` call is used. Distributions are implemented from
their definitions: regularised incomplete beta (continued fraction), t tail,
exact binomial pmf/CDF, Clopper–Pearson by bisection on the exact tails,
Wilcoxon rank sums with a tie- and continuity-corrected normal approximation,
and a hand-coded cluster-robust Poisson sandwich estimator.

| Check | Recomputed | Stored | Agrees | Note |
|---|---|---|---|---|
| outcome counts H/D/A | `{'H': 162, 'D': 104, 'A': 114}` | `{'H': 162, 'D': 104, 'A': 114}` | yes | results/outcome_counts.csv |
| mean home goals | `1.526316` | `1.5263` | yes | results/goals_summary.csv |
| mean away goals | `1.223684` | `1.2237` | yes | results/goals_summary.csv |
| mean goal difference | `0.302632` | `0.3026` | yes | results/goals_summary.csv |
| mean home SOT | `4.502632` | `4.5026` | yes | results/sots_summary.csv |
| mean away SOT | `3.871053` | `3.8711` | yes | results/sots_summary.csv |
| mean SOT difference | `0.631579` | `0.6316` | yes | results/sots_summary.csv |
| FTR consistent with sign(FTHG-FTAG), all rows | `0` | `0` | yes | internal consistency check |
| t statistic (goals, one-sample on GD) | `3.6424` | `3.6424` | yes | independent of scipy |
| two-sided p (goals) | `0.000308` | `0.000308` | yes | t df=379 tail via incomplete beta |
| one-sided p (goals) | `0.000154` | `0.000154` | yes | half the two-sided p |
| 95% CI goals (two-sided, normal approx) | `[0.1398, 0.4655]` | `[0.1398, 0.4655]` | yes | mean +/- 1.96*SE |
| 95% CI goals (two-sided, t-based) | `[0.1393, 0.466]` | `[0.1393, 0.466]` | yes | autonomous run's convention |
| Cohen's d (goals) | `0.1869` | `0.1869` | yes | mean/sd of paired differences |
| t statistic (SOT) | `3.7376` | `3.7376` | yes |  |
| two-sided p (SOT) | `0.000214` | `0.000214` | yes |  |
| Cohen's d (SOT) | `0.1917` | `0.1917` | yes |  |
| Wilcoxon n_zero (goals) | `104` | `104` | yes | draws dropped by default zero handling |
| Wilcoxon T+ (goals) | `24051.0` | `24051` | yes | one-sided 'greater' statistic |
| Wilcoxon T- (goals) = two-sided statistic | `14175.0` | `14175` | yes | min(T+,T-) |
| Wilcoxon two-sided p (goals, normal approx) | `0.000145` | `0.000145` | yes | hand-coded normal approx with tie + continuity correction |
| Wilcoxon n_zero (SOT) | `43` | `43` | yes |  |
| Wilcoxon T+ (SOT) | `35183.0` | `35183` | yes | one-sided statistic |
| Wilcoxon two-sided p (SOT, normal approx) | `0.000167` | `0.000167` | yes |  |
| decided matches | `276` | `276` | yes |  |
| home wins among decided | `162` | `162` | yes |  |
| exact binomial two-sided p | `0.004581` | `0.004581` | yes | sum of pmf over outcomes <= observed |
| exact binomial one-sided p | `0.00229` | `0.00229` | yes |  |
| Clopper-Pearson two-sided 95% CI | `[0.5264, 0.6456]` | `[0.5264, 0.6456]` | yes | bisection on the exact binomial tail, no scipy |
| teams found | `20` | `20` | yes |  |
| mean home PPG | `1.5526` | `1.5526` | yes |  |
| mean away PPG | `1.1737` | `1.1737` | yes |  |
| team-level paired t (n=20) | `4.087` | `4.087` | yes | clubs as units |
| team-level paired t p | `0.000628` | `0.000628` | yes |  |
| clubs home PPG > away PPG | `15` | `15` | yes | 4 reversed, 1 level |
| clubs away PPG > home PPG | `4` | `4` | yes |  |
| Poisson IRR (home vs away) | `1.2473` | `1.2473` | yes | unadjusted Poisson: exp(coef) = ratio of means |
| cluster count for Poisson GLM | `20` | `20` | yes | clubs |
| Poisson cluster SE (no small-sample correction) | `0.0598` | `0.0614` | **NO** | hand-coded sandwich |
| Poisson cluster SE (statsmodels-style correction) | `0.0614` | `0.0614` | yes | G/(G-1)*(N-1)/(N-k) = 1.0540 |
| Poisson p (no correction) | `0.00022` | `0.000319` | **NO** |  |
| Poisson p (with correction) | `0.000319` | `0.000319` | yes |  |
| market implied home share | `0.4368` | `0.4368` | yes | proportional de-vig of AvgH/D/A |
| observed vs market binomial p | `0.7174` | `0.7174` | yes | opening odds, 380 matches |
| sensitivity mean GD | `0.296` | `0.296` | yes | 5 largest |GD| dropped |
| sensitivity t | `3.6989` | `3.6989` | yes |  |
| sensitivity p (two-sided) | `0.000249` | `0.000249` | yes |  |

**Result: 47 checks, 2 disagreements.**

## Notes on the two flagged differences

Both flagged items are versions of the **same** quantity, the cluster-robust
standard error of the Poisson home coefficient:

- Without a small-sample correction the hand-coded sandwich estimator gives
  SE = 0.0598 (p = 0.000220).
- With the correction factor G/(G-1)·(N-1)/(N-k) = 1.0540 it gives
  SE = 0.0614 (p = 0.000319), which reproduces the stored value
  (SE 0.0614, p 0.000319) exactly.

This is **not** a discrepancy in the stored result: it identifies which variant
statsmodels used (the small-sample-corrected CRVE). Both variants are
significant at p < 0.001. The stored value is therefore reproducible from the
same estimator definition, and the choice of variant does not affect any
conclusion — but the report should state which variant it relies on, and note
that 20 clusters is a small number for cluster-robust asymptotics.

## Scope and limits of this check

- The Wilcoxon p-values here use a tie- and continuity-corrected **normal
  approximation**, which is what scipy uses at n > 25; they agree to ~1e-6 but
  are not an independent exact permutation calculation.
- The implementation was written by the same AI agent lineage that produced the
  original analyses. It is independent *code*, not an independent *author*.
- No external source was consulted: the raw data are taken as given.
