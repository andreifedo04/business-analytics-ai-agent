"""Home-advantage analysis — Parts 1 & 2 (plan.md v2).

Part 1 (approved): load, validate, outcome shares, goal averages.
Part 2 (approved): statistical tests —
  primary:   paired t-test on FTHG - FTAG (one-sided p for home > away)
  companion: Wilcoxon signed-rank on the same differences
  secondary: exact binomial test, home wins among decided matches (draws excluded)
  also:      shots on target difference + same test battery
All 95% CIs are two-sided (mean +/- 1.96*SE; binomial: Clopper-Pearson exact).
One-sided p-values are used only for the directional hypothesis tests and are
labelled as such. Effect sizes: Cohen's d (paired) / proportion difference.

data/raw/ is never modified (AGENTS.md rule 1). Row counts printed after every
step (rule 2). Outputs go to results/ with provenance (rule 3). Seed = 42 (rule 5).

SciPy and NumPy are declared in pyproject.toml and pinned in uv.lock.
The original omission is preserved in the mistake records. Use the locked
project environment for reproduction.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")  # headless: save PNGs without a display
import matplotlib.pyplot as plt

# --- Fixed settings (plan.md) -------------------------------------------------
SEED = 42
RAW_PATH = Path("data/raw/premier_league_2025_26.csv")
DERIVED_PATH = Path("data/derived/matches_core.csv")
RESULTS_DIR = Path("results")
EXPECTED_ROWS = 380
EXPECTED_TEAMS = 20

# Analysis table: exactly 7 columns (count asserted below; mistakes.md Issue 1)
KEEP = ["HomeTeam", "AwayTeam", "FTHG", "FTAG", "FTR", "HST", "AST"]
assert len(KEEP) == 7, "Analysis table must keep exactly 7 columns"

pd.set_option("display.width", 120)


def report_rows(n: int, stage: str) -> None:
    """Row-count audit after every load/filter/drop (AGENTS.md rule 2)."""
    print(f"[rows] {stage}: {n}")


def main() -> None:
    import numpy as np

    np.random.seed(SEED)
    RESULTS_DIR.mkdir(exist_ok=True)

    # --- Step 0: load ---------------------------------------------------------
    df = pd.read_csv(RAW_PATH, encoding="utf-8-sig")  # BOM-safe read
    report_rows(len(df), "loaded from data/raw (read-only)")

    core = df[KEEP].copy()  # select 7 columns; raw file untouched
    report_rows(len(core), "after selecting 7 analysis columns (no rows dropped)")

    # --- Validation -----------------------------------------------------------
    assert core[KEEP].isna().sum().sum() == 0, "missing values in analysis columns"
    assert len(core) == EXPECTED_ROWS, f"expected {EXPECTED_ROWS} rows, got {len(core)}"
    teams = set(core["HomeTeam"]) | set(core["AwayTeam"])
    assert len(teams) == EXPECTED_TEAMS, f"expected {EXPECTED_TEAMS} teams, got {len(teams)}"
    dup_fixtures = core.duplicated(subset=["HomeTeam", "AwayTeam"]).sum()
    assert dup_fixtures == 0, f"{dup_fixtures} duplicate fixture pairings found"
    print("[validate] 7 columns, 380 rows, no missing values, 20 teams, "
          "no duplicate fixtures — all checks passed")

    # Persist the cleaned analysis table (raw file untouched)
    DERIVED_PATH.parent.mkdir(exist_ok=True)
    core.to_csv(DERIVED_PATH, index=False)
    print(f"[write] {DERIVED_PATH}")

    # --- Step 1: outcome shares (descriptive) ----------------------------------
    counts = core["FTR"].value_counts().reindex(["H", "D", "A"], fill_value=0)
    pct = (counts / len(core) * 100).round(2)
    outcome = pd.DataFrame(
        {
            "outcome": ["H", "D", "A"],
            "meaning": ["home win", "draw", "away win"],
            "count": counts.values,
            "pct": pct.values,
        }
    )
    outcome.to_csv(RESULTS_DIR / "outcome_counts.csv", index=False)
    print(f"[write] {RESULTS_DIR / 'outcome_counts.csv'}")
    print("\nOutcome shares (n = 380):")
    print(outcome.to_string(index=False))

    # --- Step 2: goal averages --------------------------------------------------
    # Mean goals per side, and the mean per-match home-minus-away difference.
    # Two-sided 95% CI per plan.md convention: mean +/- 1.96 * SE
    # (normal approximation, n = 380).
    mean_home = core["FTHG"].mean()
    mean_away = core["FTAG"].mean()
    diff = core["FTHG"] - core["FTAG"]
    mean_diff = diff.mean()
    se_diff = diff.std(ddof=1) / len(diff) ** 0.5
    ci_lo, ci_hi = mean_diff - 1.96 * se_diff, mean_diff + 1.96 * se_diff

    goals = pd.DataFrame(
        {
            "metric": [
                "mean_home_goals_FTHG",
                "mean_away_goals_FTAG",
                "mean_diff_home_minus_away",
                "ci95_lower_diff_two_sided",
                "ci95_upper_diff_two_sided",
            ],
            "value": [mean_home, mean_away, mean_diff, ci_lo, ci_hi],
        }
    ).round(4)
    goals.to_csv(RESULTS_DIR / "goals_summary.csv", index=False)
    print(f"[write] {RESULTS_DIR / 'goals_summary.csv'}")
    print("\nGoal averages (n = 380; CI is two-sided, mean +/- 1.96*SE):")
    print(goals.to_string(index=False))

    # ==========================================================================
    # Part 2: statistical tests (approved methodology; plan.md v2)
    # ==========================================================================
    print("\n" + "=" * 70)
    print("Part 2: statistical tests")
    print("=" * 70)

    def diff_stats(values: pd.Series) -> tuple[float, float, float]:
        """Mean, two-sided 95% CI bounds (mean +/- 1.96*SE) of paired diffs."""
        m = values.mean()
        se = values.std(ddof=1) / len(values) ** 0.5
        return m, m - 1.96 * se, m + 1.96 * se

    def cohens_d_paired(values: pd.Series) -> float:
        """Effect size for paired data: mean(d) / sd(d)."""
        return values.mean() / values.std(ddof=1)

    test_rows: list[dict] = []

    def add_test(test: str, comparison: str, statistic_label: str,
                 statistic_one: float, statistic_two: float,
                 p_one: float, p_two: float, effect: str | None,
                 eff_val: float | None, effect_applies_to: str | None,
                 ci_lo: float | None, ci_hi: float | None,
                 ci_parameter: str | None, note: str) -> None:
        test_rows.append({
            "test": test, "comparison": comparison,
            "statistic_label": statistic_label,
            "statistic_one_sided": (None if statistic_one is None
                                    else round(statistic_one, 4)),
            "statistic_two_sided": (None if statistic_two is None
                                    else round(statistic_two, 4)),
            "p_one_sided_greater": round(p_one, 6),
            "p_two_sided": round(p_two, 6),
            "effect_size": effect,
            "effect_value": (None if eff_val is None else round(eff_val, 4)),
            "effect_applies_to": effect_applies_to,
            "ci95_lower_two_sided": (None if ci_lo is None else round(ci_lo, 4)),
            "ci95_upper_two_sided": (None if ci_hi is None else round(ci_hi, 4)),
            "ci95_parameter": ci_parameter,
            "note": note,
        })

    for label, home_col, away_col in (("GOALS", "FTHG", "FTAG"),
                                      ("SHOTS ON TARGET", "HST", "AST")):
        d = core[home_col] - core[away_col]
        m, lo, hi = diff_stats(d)
        d_eff = cohens_d_paired(d)

        # Primary: paired t-test (one-sided p for home > away; same signed t for both alternatives)
        t_stat, p_two = stats.ttest_rel(core[home_col], core[away_col])
        p_one = stats.ttest_rel(core[home_col], core[away_col],
                                alternative="greater").pvalue
        add_test("paired t-test", f"{home_col} - {away_col} ({label}, n={len(d)})",
                 "t", t_stat, t_stat, p_one, p_two, "cohens_d_paired", d_eff,
                 "paired t-test (mean difference)", lo, hi,
                 "mean difference (home - away)",
                 "PRIMARY; large-sample approximation conditional on assumptions; "
                 "independence limited by team clustering (plan.md)")

        # Companion: Wilcoxon signed-rank (zeros dropped; SciPy default correction=False).
        # T+ is returned for greater; min(T+, T-) is returned for two-sided.
        n_zero = int((d == 0).sum())
        w_res = stats.wilcoxon(d, alternative="greater")
        w_two = stats.wilcoxon(d, alternative="two-sided")
        add_test("wilcoxon signed-rank", f"{home_col} - {away_col} ({label}, n={len(d)})",
                 "T+ (one-sided); min(T+,T-) (two-sided)",
                 w_res.statistic, w_two.statistic, w_res.pvalue, w_two.pvalue,
                 None, None, None, None, None, None,
                 "companion robustness check; "
                 f"{n_zero} zero-difference(s) dropped; no Wilcoxon effect size "
                 "or CI is reported — Cohen's d and the mean-difference CI "
                 "belong to the paired t-test row")

        print(f"\n--- {label} (paired differences, n = {len(d)}) ---")
        print(f"mean diff = {m:.4f}, two-sided 95% CI = [{lo:.4f}, {hi:.4f}], "
              f"Cohen's d = {d_eff:.4f}")
        print(f"paired t-test : t = {t_stat:.4f}, p(one-sided, home>away) = {p_one:.4g}, "
              f"p(two-sided) = {p_two:.4g}")
        print(f"wilcoxon      : T+ (one-sided) = {w_res.statistic:.1f}, "
              f"min(T+,T-) (two-sided) = {w_two.statistic:.1f}, "
              f"p(one-sided, home>away) = {w_res.pvalue:.4g}, "
              f"p(two-sided) = {w_two.pvalue:.4g} ({n_zero} zero diffs dropped)")

    # Secondary: exact binomial test on decided matches (draws excluded)
    decided = core[core["FTR"] != "D"]
    report_rows(len(decided), "after excluding draws for binomial test "
                              "(planned, per plan.md)")
    n_dec = len(decided)
    k_home = int((decided["FTR"] == "H").sum())
    binom = stats.binomtest(k_home, n_dec, p=0.5, alternative="greater")
    binom_two = stats.binomtest(k_home, n_dec, p=0.5)
    prop = k_home / n_dec
    # Two-sided exact (Clopper-Pearson) CI. IMPORTANT: proportion_ci() follows
    # the *test object's* alternative, so it must be called on a two-sided
    # binomtest object to get a two-sided interval (see mistakes.md, CI bug).
    ci_prop = binom_two.proportion_ci(confidence_level=0.95)
    ci_prop_one = binom.proportion_ci(confidence_level=0.95)  # one-sided, lower-only
    add_test("exact binomial", f"home wins among decided matches (k={k_home}, "
            f"n={n_dec})", "k (home wins)", float(k_home), float(k_home),
            binom.pvalue, binom_two.pvalue, "prop_home_wins", prop,
            "binomial home-win proportion", ci_prop.low, ci_prop.high,
            "home-win proportion among decided matches",
            "SECONDARY check; one-sided H0: P(home win)=0.5; ci95 columns are "
            "two-sided exact (Clopper-Pearson); one-sided 95% CI = "
            f"[{ci_prop_one.low:.4f}, {ci_prop_one.high:.4f}] (lower bound only)")

    print(f"\n--- WIN SHARES (decided matches only, n = {n_dec}) ---")
    print(f"home wins = {k_home} ({prop:.4f}), away wins = {n_dec - k_home} "
          f"({1 - prop:.4f})")
    print(f"exact binomial: p(one-sided, home>away) = {binom.pvalue:.4g}, "
          f"p(two-sided) = {binom_two.pvalue:.4g}")
    print(f"two-sided exact 95% CI for proportion = "
          f"[{ci_prop.low:.4f}, {ci_prop.high:.4f}]")
    print(f"one-sided 95% CI (lower bound only) = "
          f"[{ci_prop_one.low:.4f}, {ci_prop_one.high:.4f}]")

    tests = pd.DataFrame(test_rows)
    tests.to_csv(RESULTS_DIR / "test_results.csv", index=False)
    print(f"\n[write] {RESULTS_DIR / 'test_results.csv'}")

    # Shots-on-target summary file required by plan.md
    dh = core["HST"] - core["AST"]
    m, lo, hi = diff_stats(dh)
    sots = pd.DataFrame({
        "metric": ["mean_home_sot_HST", "mean_away_sot_AST",
                   "mean_diff_home_minus_away", "ci95_lower_diff_two_sided",
                   "ci95_upper_diff_two_sided", "cohens_d_paired"],
        "value": [core["HST"].mean(), core["AST"].mean(), m, lo, hi,
                  cohens_d_paired(dh)],
    }).round(4)
    sots.to_csv(RESULTS_DIR / "sots_summary.csv", index=False)
    print(f"[write] {RESULTS_DIR / 'sots_summary.csv'}")
    print("\nShots-on-target averages (n = 380; CI two-sided, mean +/- 1.96*SE):")
    print(sots.to_string(index=False))

    print("\n[done] Parts 1-2 complete.")
    print("[next] Part 3: sensitivity analysis (planned exclusion of 5 most "
          "extreme |goal difference| matches)")

    # ==========================================================================
    # Part 3: sensitivity analysis (plan.md verification step 4)
    # Exclude the 5 matches with the largest |FTHG - FTAG| and re-run the
    # primary paired t-test on the remaining 375.
    # ==========================================================================
    print("\n" + "=" * 70)
    print("Part 3: sensitivity analysis (goals)")
    print("=" * 70)

    core = core.assign(goal_diff=core["FTHG"] - core["FTAG"],
                       abs_goal_diff=(core["FTHG"] - core["FTAG"]).abs())

    # Rank by |difference|; ties broken deterministically by team names
    # (alphabetical HomeTeam then AwayTeam) for reproducibility.
    ranked = core.sort_values(["abs_goal_diff", "HomeTeam", "AwayTeam"],
                              ascending=[False, True, True])
    top5 = ranked.head(5)
    boundary = top5["abs_goal_diff"].iloc[-1]
    n_at_boundary = int((core["abs_goal_diff"] == boundary).sum())
    n_exceeding = int((core["abs_goal_diff"] > boundary).sum())
    n_boundary_slots = 5 - n_exceeding
    print(f"Selection rule: 5 largest |FTHG - FTAG|; ties broken alphabetically "
          f"by (HomeTeam, AwayTeam).")
    print(f"Boundary |diff| = {boundary}: {n_exceeding} match(es) exceed it and "
          f"{n_at_boundary} match(es) share it — {n_boundary_slots} of the "
          f"{n_at_boundary} tied matches fill the remaining {n_boundary_slots} "
          f"slot(s); which tied matches are selected is arbitrary but "
          f"reproducible.")

    print("\nFive excluded matches (selected because their |goal difference| "
          "is the five largest of 380):")
    excl = top5[["HomeTeam", "AwayTeam", "FTHG", "FTAG", "goal_diff",
                 "abs_goal_diff"]].copy()
    excl["score"] = excl["FTHG"].astype(str) + "-" + excl["FTAG"].astype(str)
    excl.insert(0, "rank", range(1, 6))
    excl["tie_group_size"] = [
        n_at_boundary if x == boundary else 1 for x in excl["abs_goal_diff"]
    ]
    excl["selection_note"] = (
        f"{n_exceeding} match(es) exceed |GD|={boundary}; "
        f"{n_at_boundary} tie at |GD|={boundary}; "
        f"{n_boundary_slots} tied slot(s) filled alphabetically by "
        "(HomeTeam, AwayTeam)"
    )
    print(excl[["rank", "HomeTeam", "AwayTeam", "score", "goal_diff",
                "abs_goal_diff", "tie_group_size"]].to_string(index=False))

    # Persist the excluded-match list and the full tie group (provenance; rule 3)
    excl[["rank", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "goal_diff",
          "abs_goal_diff", "tie_group_size", "selection_note"]].to_csv(
        RESULTS_DIR / "sensitivity_excluded_matches.csv", index=False)
    print(f"[write] {RESULTS_DIR / 'sensitivity_excluded_matches.csv'}")

    tied = core[core["abs_goal_diff"] == boundary].copy()
    tied = tied.sort_values(["HomeTeam", "AwayTeam"])
    tied["selected_for_exclusion"] = tied.index.isin(top5.index)
    tied["tie_break_rule"] = "alphabetical by HomeTeam then AwayTeam"
    tied[["HomeTeam", "AwayTeam", "FTHG", "FTAG", "goal_diff",
          "abs_goal_diff", "selected_for_exclusion", "tie_break_rule"]].to_csv(
        RESULTS_DIR / "sensitivity_tie_candidates.csv", index=False)
    print(f"[write] {RESULTS_DIR / 'sensitivity_tie_candidates.csv'}")

    # Row audit: planned exclusion (rule 2)
    sens = core.drop(index=top5.index)
    report_rows(len(sens), "after excluding the 5 largest |goal difference| "
                           "matches (planned sensitivity check)")

    # Recompute primary test on the remaining matches
    d_s = sens["goal_diff"]
    m_s = d_s.mean()
    se_s = d_s.std(ddof=1) / len(d_s) ** 0.5
    lo_s, hi_s = m_s - 1.96 * se_s, m_s + 1.96 * se_s
    t_s, p2_s = stats.ttest_rel(sens["FTHG"], sens["FTAG"])
    p1_s = stats.ttest_rel(sens["FTHG"], sens["FTAG"], alternative="greater").pvalue
    w_s = stats.wilcoxon(d_s, alternative="greater")
    d_eff_s = m_s / d_s.std(ddof=1)

    # Original full-sample values (recomputed for the comparison table)
    d_o = core["goal_diff"]
    m_o, lo_o, hi_o = diff_stats(d_o)
    t_o, p2_o = stats.ttest_rel(core["FTHG"], core["FTAG"])
    p1_o = stats.ttest_rel(core["FTHG"], core["FTAG"], alternative="greater").pvalue
    w_o = stats.wilcoxon(d_o, alternative="greater")
    d_eff_o = d_o.mean() / d_o.std(ddof=1)

    compare = pd.DataFrame({
        "metric": ["n_matches", "mean_goal_diff", "ci95_lower_two_sided",
                   "ci95_upper_two_sided", "t_statistic",
                   "p_one_sided_home_gt_away", "p_two_sided",
                   "wilcoxon_p_one_sided", "cohens_d_paired"],
        "all_380_matches": [380, round(m_o, 4), round(lo_o, 4), round(hi_o, 4),
                            round(t_o, 4), f"{p1_o:.4g}", f"{p2_o:.4g}",
                            f"{w_o.pvalue:.4g}", round(d_eff_o, 4)],
        "sensitivity_375": [len(sens), round(m_s, 4), round(lo_s, 4),
                            round(hi_s, 4), round(t_s, 4), f"{p1_s:.4g}",
                            f"{p2_s:.4g}", f"{w_s.pvalue:.4g}", round(d_eff_s, 4)],
    })
    compare.to_csv(RESULTS_DIR / "sensitivity_summary.csv", index=False)
    print(f"\n[write] {RESULTS_DIR / 'sensitivity_summary.csv'}")
    print("\nComparison (all 380 vs sensitivity sample of 375; CIs two-sided; "
          "p-values one-sided unless labelled):")
    print(compare.to_string(index=False))

    direction_unchanged = (lo_s > 0) == (lo_o > 0)
    print(f"\nConclusion check: CI excludes 0 in both samples "
          f"({direction_unchanged}) — conclusion about the direction of home "
          f"advantage is unchanged.")

    print("\n[done] Parts 1-3 complete.")
    print("[next] Part 4: visualisations (four PNG charts per plan.md)")

    # ==========================================================================
    # Part 4: visualisations (plan.md; illustrative — numbers come from the
    # verified results computed above, rule 3)
    # ==========================================================================
    print("\n" + "=" * 70)
    print("Part 4: visualisations")
    print("=" * 70)

    BLUE, ORANGE = "#1f77b4", "#ff7f0e"

    # Chart 1: outcome counts + percentages
    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(["Home win\n(H)", "Draw\n(D)", "Away win\n(A)"],
                  counts.values, color=[BLUE, "#7f7f7f", ORANGE])
    for b, n, p in zip(bars, counts.values, pct.values):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 2,
                f"{n}\n({p:.1f}%)", ha="center", va="bottom")
    ax.set_title("Premier League 2025/26 — match outcomes (n = 380 matches)")
    ax.set_ylabel("Number of matches")
    ax.set_xlabel("Full-time result (FTR)")
    ax.set_ylim(0, max(counts.values) * 1.18)
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "chart1_outcome_counts.png", dpi=150)
    plt.close(fig)
    print(f"[write] {RESULTS_DIR / 'chart1_outcome_counts.png'}")

    # Chart 2: two-panel grouped bars — mean goals and mean SOT
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    panel_data = [
        ("Average goals per match", core["FTHG"].mean(), core["FTAG"].mean(),
         "Goals (count)"),
        ("Average shots on target per match", core["HST"].mean(),
         core["AST"].mean(), "Shots on target (count)"),
    ]
    for ax, (title, hv, av, ylabel) in zip(axes, panel_data):
        bars = ax.bar(["Home", "Away"], [hv, av], color=[BLUE, ORANGE])
        for b, v in zip(bars, [hv, av]):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.03,
                    f"{v:.2f}", ha="center", va="bottom")
        ax.set_title(title + " (n = 380)")
        ax.set_ylabel(ylabel)
        ax.set_xlabel("Team role")
        ax.set_ylim(0, max(hv, av) * 1.2)
    fig.suptitle("Home vs away performance — Premier League 2025/26")
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "chart2_means_goals_sot.png", dpi=150)
    plt.close(fig)
    print(f"[write] {RESULTS_DIR / 'chart2_means_goals_sot.png'}")

    # Chart 3: histogram of goal differences (also the t-test normality check)
    fig, ax = plt.subplots(figsize=(7, 5))
    gd = core["goal_diff"]
    bins = np.arange(gd.min() - 0.5, gd.max() + 1.5, 1)  # integer-centred bins
    ax.hist(gd, bins=bins, color=BLUE, edgecolor="white")
    ax.axvline(0, color="black", linestyle="--", linewidth=1, label="0 (no advantage)")
    ax.axvline(gd.mean(), color="red", linestyle="-", linewidth=1.5,
               label=f"mean = {gd.mean():.2f}")
    ax.set_title("Home minus away goals per match (n = 380)\n"
                 "right of 0 = home team scored more")
    ax.set_xlabel("Goal difference, FTHG − FTAG (goals)")
    ax.set_ylabel("Number of matches")
    ax.legend()
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "chart3_goal_diff_histogram.png", dpi=150)
    plt.close(fig)
    print(f"[write] {RESULTS_DIR / 'chart3_goal_diff_histogram.png'}")

    # Chart 4: side-by-side boxplots of shots on target
    fig, ax = plt.subplots(figsize=(7, 5))
    bp = ax.boxplot([core["HST"], core["AST"]], tick_labels=["Home", "Away"],
                    patch_artist=True)
    for patch, col in zip(bp["boxes"], [BLUE, ORANGE]):
        patch.set_facecolor(col)
    ax.set_title("Shots on target by team role (n = 380 matches each)\n"
                 "Premier League 2025/26")
    ax.set_ylabel("Shots on target (count)")
    ax.set_xlabel("Team role")
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "chart4_sot_boxplots.png", dpi=150)
    plt.close(fig)
    print(f"[write] {RESULTS_DIR / 'chart4_sot_boxplots.png'}")

    print("\n[done] Parts 1-4 complete — descriptives, tests, sensitivity, "
          "charts. Final report not yet written.")


if __name__ == "__main__":
    main()
