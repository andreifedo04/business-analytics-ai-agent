"""
Autonomous analysis: Home advantage in the 2025/26 Premier League
Step 2: main statistical analysis.

Primary endpoint (declared in advance): full-time goal difference from the home
team's perspective (FTHG - FTAG). All other endpoints are secondary/descriptive.
Two-sided tests throughout, alpha = 0.05.

Random seed: 202526 (fixed per AGENTS.md rule 5).
All model/test calls and their outputs are logged to results/autonomous/analysis_results.json.

This script only READS data/raw/; it writes nothing outside results/autonomous/.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.stats as st
import statsmodels.api as sm
from statsmodels.discrete.discrete_model import NegativeBinomial

SEED = 202526
rng = np.random.default_rng(SEED)
N_BOOT = 10000
ALPHA = 0.05

RAW = Path("data/raw/premier_league_2025_26.csv")
OUT = Path("results/autonomous")
OUT.mkdir(parents=True, exist_ok=True)

statlog = []  # every statistical call gets an entry here


def log_call(name, call, result):
    statlog.append({"name": name, "call": call, "result": result})
    print(f"[test] {name}: {result}")


def boot_ci(values, n_boot=N_BOOT, seed=rng, statistic=np.mean):
    """Bootstrap CI for the mean (resampling matches with replacement)."""
    vals = np.asarray(values, dtype=float)
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    stats = statistic(vals[idx], axis=1)
    lo, hi = np.percentile(stats, [100 * ALPHA / 2, 100 * (1 - ALPHA / 2)])
    return float(lo), float(hi)


# ================================================================ load
df = pd.read_csv(RAW, encoding="utf-8-sig")
print(f"[load] rows: {len(df)} (reason: full dataset, no filters applied)")

# Derived variables
df["GD"] = df["FTHG"] - df["FTAG"]          # primary endpoint
df["DateParsed"] = pd.to_datetime(df["Date"], format="%d/%m/%Y")
df["home_points"] = df["FTR"].map({"H": 3, "D": 1, "A": 0})
df["away_points"] = df["FTR"].map({"A": 3, "D": 1, "H": 0})

PROMOTED = ["Leeds", "Burnley", "Sunderland"]  # promoted from Championship 2024/25
BIG_SIX = ["Arsenal", "Chelsea", "Liverpool", "Man City", "Man United", "Tottenham"]

# ================================================================ descriptive layer
res_desc = {}
res_desc["n_matches"] = int(len(df))
res_desc["home_wins"] = int((df["FTR"] == "H").sum())
res_desc["draws"] = int((df["FTR"] == "D").sum())
res_desc["away_wins"] = int((df["FTR"] == "A").sum())
res_desc["home_win_pct"] = 100 * res_desc["home_wins"] / len(df)
res_desc["draw_pct"] = 100 * res_desc["draws"] / len(df)
res_desc["away_win_pct"] = 100 * res_desc["away_wins"] / len(df)
res_desc["mean_home_goals"] = float(df["FTHG"].mean())
res_desc["mean_away_goals"] = float(df["FTAG"].mean())
res_desc["mean_gd"] = float(df["GD"].mean())
res_desc["median_gd"] = float(df["GD"].median())
print(f"[desc] {json.dumps(res_desc, indent=2)}")

# Per-team home vs away performance (shows whether the effect is league-wide)
per_team = []
for team in sorted(set(df["HomeTeam"]) | set(df["AwayTeam"])):
    hm = df[df["HomeTeam"] == team]
    aw = df[df["AwayTeam"] == team]
    per_team.append({
        "team": team,
        "home_games": len(hm), "away_games": len(aw),
        "home_ppg": hm["home_points"].mean(), "away_ppg": aw["away_points"].mean(),
        "home_gd_per_game": hm["GD"].mean(), "away_gd_per_game": (-aw["GD"]).mean(),
        "home_win_pct": 100 * (hm["FTR"] == "H").mean(),
        "away_win_pct": 100 * (aw["FTR"] == "A").mean(),
    })
per_team = pd.DataFrame(per_team)
per_team["ppg_diff"] = per_team["home_ppg"] - per_team["away_ppg"]
per_team.to_csv(OUT / "per_team_home_away.csv", index=False)
print(f"[save] per-team table -> {OUT / 'per_team_home_away.csv'} ({len(per_team)} rows, 1 per team)")

# Team-level paired test: each team's home PPG vs its own away PPG (n=20 pairs).
# Teams are the units here, but clubs share fixtures; dependence is not eliminated.
tt_teams = st.ttest_rel(per_team["home_ppg"], per_team["away_ppg"])
log_call("Paired t-test: team home PPG vs team away PPG (n=20 teams)",
         "scipy.stats.ttest_rel(home_ppg, away_ppg)",
         {"t": float(tt_teams.statistic), "p": float(tt_teams.pvalue),
          "mean_home_ppg": float(per_team["home_ppg"].mean()),
          "mean_away_ppg": float(per_team["away_ppg"].mean()),
          "mean_diff": float(per_team["ppg_diff"].mean())})
wr_teams = st.wilcoxon(per_team["home_ppg"], per_team["away_ppg"])
log_call("Paired Wilcoxon: team home PPG vs team away PPG (n=20 teams)",
         "scipy.stats.wilcoxon(home_ppg, away_ppg)",
         {"statistic": float(wr_teams.statistic), "p": float(wr_teams.pvalue)})

# ================================================================ primary endpoint: goal difference
# 1) One-sample t-test on match-level GD
tt_gd = st.ttest_1samp(df["GD"], 0.0)
gd_ci_t = st.ttest_1samp(df["GD"], 0.0).confidence_interval(1 - ALPHA)
log_call("PRIMARY: one-sample t-test of match goal difference vs 0 (n=380)",
         "scipy.stats.ttest_1samp(FTHG-FTAG, 0)",
         {"t": float(tt_gd.statistic), "p": float(tt_gd.pvalue),
          "mean_gd": float(df["GD"].mean()),
          "ci95": [float(gd_ci_t.low), float(gd_ci_t.high)]})

# 2) One-sample Wilcoxon (rank-based, robust to blowouts)
wil_gd = st.wilcoxon(df["GD"], alternative="two-sided")
log_call("PRIMARY (robust): one-sample Wilcoxon on match goal difference vs 0 (n=380)",
         "scipy.stats.wilcoxon(FTHG-FTAG)",
         {"statistic": float(wil_gd.statistic), "p": float(wil_gd.pvalue)})

# 3) Bootstrap CI for mean GD (10,000 resamples, seed 202526)
gd_boot = boot_ci(df["GD"], statistic=np.mean)
log_call("PRIMARY: bootstrap 95% CI for mean goal difference (10,000 resamples, seed 202526)",
         "np.random.default_rng(202526); percentile bootstrap of mean(FTHG-FTAG)",
         {"mean_gd": float(df["GD"].mean()), "ci95": gd_boot})

# ================================================================ goals: paired counts + Poisson GLM
wil_goals = st.wilcoxon(df["FTHG"], df["FTAG"])
log_call("SECONDARY: paired Wilcoxon, home goals vs away goals within match (n=380 pairs)",
         "scipy.stats.wilcoxon(FTHG, FTAG)",
         {"statistic": float(wil_goals.statistic), "p": float(wil_goals.pvalue),
          "mean_home_goals": float(df["FTHG"].mean()), "mean_away_goals": float(df["FTAG"].mean())})

# Long format: 2 rows per match (one per team), home indicator; cluster by team
long_rows = []
for _, m in df.iterrows():
    long_rows.append({"goals": m["FTHG"], "home": 1, "team": m["HomeTeam"], "match_id": m.name})
    long_rows.append({"goals": m["FTAG"], "home": 0, "team": m["AwayTeam"], "match_id": m.name})
long_df = pd.DataFrame(long_rows)
print(f"[rows] long-format goals dataset: {len(long_df)} rows "
      f"(reason: each match contributes one home row + one away row)")
groups_team = long_df["team"].values

# Overdispersion check first (plain Poisson, unclustered SEs for diagnostics)
pois_diag = sm.GLM(long_df["goals"], sm.add_constant(long_df["home"]),
                   family=sm.families.Poisson()).fit()
dispersion = pois_diag.pearson_chi2 / pois_diag.df_resid
print(f"[diag] Poisson Pearson dispersion (chi2/df): {dispersion:.3f} "
      f"(values > ~2 indicate overdispersion)")
log_call("DIAGNOSTIC: Poisson GLM dispersion check",
         "statsmodels GLM(Poisson) goals ~ home; pearson_chi2/df_resid",
         {"dispersion": float(dispersion)})

# Poisson GLM with cluster-robust SEs by team
pois = sm.GLM(long_df["goals"], sm.add_constant(long_df["home"]),
              family=sm.families.Poisson()).fit(
    cov_type="cluster", cov_kwds={"groups": groups_team})
log_call("SECONDARY: Poisson GLM, goals ~ home indicator, cluster-robust SEs by team (760 rows)",
         "statsmodels GLM(Poisson).fit(cov_type='cluster', groups=team)",
         {"home_irr": float(np.exp(pois.params["home"])),
          "home_coef": float(pois.params["home"]),
          "se": float(pois.bse["home"]), "p": float(pois.pvalues["home"]),
          "ci95_irr": [float(np.exp(x)) for x in pois.conf_int().loc["home"]]})

# Negative binomial as robustness to any overdispersion
nb = NegativeBinomial(long_df["goals"], sm.add_constant(long_df["home"])).fit(disp=0)
nb_params = nb.params
nb_p = nb.pvalues
log_call("ROBUSTNESS: negative binomial regression, goals ~ home (760 rows)",
         "statsmodels NegativeBinomial(goals ~ home)",
         {"home_coef": float(nb_params.iloc[1] if hasattr(nb_params, "iloc") else nb_params[1]),
          "home_irr": float(np.exp(nb_params.iloc[1] if hasattr(nb_params, "iloc") else nb_params[1])),
          "p": float(nb_p.iloc[1] if hasattr(nb_p, "iloc") else nb_p[1])})

# ================================================================ win rate: sign test + binomial vs market
decisive = df[df["FTR"] != "D"]
print(f"[rows] decisive matches (draws dropped for sign test): {len(decisive)} of {len(df)} "
      f"(reason: sign test applies only to decisive matches; {len(df) - len(decisive)} draws dropped)")
sign = st.binomtest(int((decisive["FTR"] == "H").sum()), len(decisive), 0.5)
log_call("SECONDARY: sign test, P(home win) = 0.5 among decisive matches",
         "scipy.stats.binomtest(home_wins, decisive_n, 0.5)",
         {"home_wins": int((decisive["FTR"] == "H").sum()),
          "decisive_n": len(decisive),
          "p": float(sign.pvalue),
          "home_win_share_decisive": float((decisive["FTR"] == "H").mean())})

# Market benchmark: de-vigged implied probabilities (proportional method) from AvgH/D/A.
# Using the mean probability in an ordinary binomial test is an approximation
# to a heterogeneous Bernoulli count; match independence is also assumed.
implied = np.column_stack([1 / df["AvgH"], 1 / df["AvgD"], 1 / df["AvgA"]])
implied = implied / implied.sum(axis=1, keepdims=True)
implied_mean = implied.mean(axis=0)
observed = np.array([(df["FTR"] == "H").mean(), (df["FTR"] == "D").mean(), (df["FTR"] == "A").mean()])
obs_home = int((df["FTR"] == "H").sum())
binom_home = st.binomtest(obs_home, len(df), implied_mean[0])
log_call("SECONDARY: observed home win frequency vs market-implied (de-vigged Avg odds)",
         "proportional de-vig of AvgH/AvgD/AvgA; scipy.stats.binomtest(observed_home_wins, 380, implied_p_home)",
         {"implied_H_D_A": [float(x) for x in implied_mean],
          "observed_H_D_A": [float(x) for x in observed],
          "p": float(binom_home.pvalue)})

# ================================================================ performance variables (secondary)
perf_rows = []
for home_col, away_col, label in [
    ("HS", "AS", "shots"), ("HST", "AST", "shots_on_target"),
    ("HF", "AF", "fouls"), ("HC", "AC", "corners"),
    ("HY", "AY", "yellow_cards"), ("HR", "AR", "red_cards"),
]:
    diff = df[home_col] - df[away_col]
    w = st.wilcoxon(df[home_col], df[away_col])
    ci = boot_ci(diff)
    entry = {
        "variable": label, "mean_home": float(df[home_col].mean()),
        "mean_away": float(df[away_col].mean()),
        "median_home": float(df[home_col].median()), "median_away": float(df[away_col].median()),
        "mean_diff": float(diff.mean()),
        "wilcoxon_p": float(w.pvalue), "boot_ci95_diff": ci,
        "role": "secondary",
    }
    perf_rows.append(entry)
    print(f"[perf] {label}: home {entry['mean_home']:.2f} vs away {entry['mean_away']:.2f} "
          f"(diff {entry['mean_diff']:.2f}, Wilcoxon p={entry['wilcoxon_p']:.4f})")
log_call("SECONDARY: paired Wilcoxon + bootstrap CI for 6 performance variables",
         "scipy.stats.wilcoxon + percentile bootstrap per variable",
         perf_rows)
perf = pd.DataFrame(perf_rows)
perf.to_csv(OUT / "performance_variables.csv", index=False)

# Half-time vs full-time timing of the advantage
wil_ht = st.wilcoxon(df["HTHG"], df["HTAG"])
log_call("SECONDARY: paired Wilcoxon, half-time home goals vs half-time away goals",
         "scipy.stats.wilcoxon(HTHG, HTAG)",
         {"statistic": float(wil_ht.statistic), "p": float(wil_ht.pvalue),
          "mean_ht_gd": float((df["HTHG"] - df["HTAG"]).mean()),
          "mean_ft_gd": float(df["GD"].mean())})

# ================================================================ robustness checks
robustness = []

# R1: first vs second half of season (split at the chronological midpoint of matches)
df_sorted = df.sort_values(["DateParsed"]).reset_index(drop=True)
half1 = df_sorted.iloc[:190].copy()
half2 = df_sorted.iloc[190:].copy()
print(f"[rows] season-half split: {len(half1)} + {len(half2)} = {len(half1) + len(half2)} "
      f"(reason: split at chronological midpoint; no matches dropped)")
for label, part in [("first_half_of_season", half1), ("second_half_of_season", half2)]:
    t = st.ttest_1samp(part["GD"], 0.0)
    robustness.append({"check": label, "n": len(part),
                       "mean_gd": float(part["GD"].mean()),
                       "p_ttest_gd": float(t.pvalue)})
log_call("ROBUSTNESS R1: goal-difference t-test in each season half",
         "scipy.stats.ttest_1samp(GD, 0) on first 190 and last 190 matches",
         robustness)

# R2: exclude matches involving promoted teams
mask_prom = df["HomeTeam"].isin(PROMOTED) | df["AwayTeam"].isin(PROMOTED)
no_prom = df[~mask_prom]
print(f"[rows] excluding promoted teams (Leeds, Burnley, Sunderland): {len(no_prom)} of {len(df)} rows kept "
      f"(reason: matches involving promoted teams dropped: {int(mask_prom.sum())})")
t = st.ttest_1samp(no_prom["GD"], 0.0)
robustness.append({"check": "exclude_promoted_teams", "n": len(no_prom),
                   "mean_gd": float(no_prom["GD"].mean()), "p_ttest_gd": float(t.pvalue)})

# R3: exclude blowouts (|GD| >= 4)
mask_blow = df["GD"].abs() >= 4
no_blow = df[~mask_blow]
print(f"[rows] excluding blowouts (|GD| >= 4): {len(no_blow)} of {len(df)} rows kept "
      f"(reason: blowout matches dropped: {int(mask_blow.sum())})")
t = st.ttest_1samp(no_blow["GD"], 0.0)
wil = st.wilcoxon(no_blow["GD"])
robustness.append({"check": "exclude_blowouts_abs_gd_ge_4", "n": len(no_blow),
                   "mean_gd": float(no_blow["GD"].mean()),
                   "p_ttest_gd": float(t.pvalue), "p_wilcoxon_gd": float(wil.pvalue)})

log_call("ROBUSTNESS R2-R3: goal-difference tests on filtered samples",
         "scipy.stats.ttest_1samp / wilcoxon on filtered frames", robustness)

# R4: effect concentration — how many teams have home PPG > away PPG?
n_pos = int((per_team["ppg_diff"] > 0).sum())
n_neg = int((per_team["ppg_diff"] < 0).sum())
robustness.append({"check": "team_level_direction",
                   "teams_with_home_ppg_gt_away": n_pos,
                   "teams_with_away_ppg_gt_home": n_neg,
                   "n_teams": len(per_team)})
log_call("ROBUSTNESS R4: count of teams with positive vs negative home-away PPG difference",
         "per_team_home_away.csv; count(ppg_diff > 0)", robustness[-1])

# R5: Big Six vs rest (descriptive, not causal)
mask_big6 = df["HomeTeam"].isin(BIG_SIX) | df["AwayTeam"].isin(BIG_SIX)
big6 = df[mask_big6]
rest = df[~mask_big6]
print(f"[rows] Big Six matches: {len(big6)}, other matches: {len(rest)} "
      f"(reason: descriptive split by club group; no rows dropped)")
robustness.append({"check": "big_six_vs_rest_mean_gd",
                   "big6_n": len(big6), "big6_mean_gd": float(big6["GD"].mean()),
                   "rest_n": len(rest), "rest_mean_gd": float(rest["GD"].mean())})

rob = pd.DataFrame(robustness)
rob.to_csv(OUT / "robustness_summary.csv", index=False)
print(f"[save] robustness table -> {OUT / 'robustness_summary.csv'} ({len(rob)} rows)")

# ================================================================ save everything
# verify raw file untouched: compare current hash to the QC-step hash
import hashlib
raw_hash_after = hashlib.md5(RAW.read_bytes()).hexdigest()
qc_hash = json.loads((OUT / "qc_summary.json").read_text())["raw_file_md5"]
assert raw_hash_after == qc_hash, "RAW FILE MODIFIED - stop and investigate"

out = {
    "seed": SEED,
    "n_bootstrap": N_BOOT,
    "alpha": ALPHA,
    "primary_endpoint": "FTHG - FTAG (match goal difference, home perspective)",
    "multiple_testing_note": ("Goal difference was declared the primary endpoint in advance. "
                              "All other tests are secondary/descriptive; p-values should not all "
                              "be read as confirmatory due to ~10 paired tests."),
    "descriptive": res_desc,
    "team_level_tests": {e["name"]: e["result"] for e in statlog if "team PPG" in e["name"]},
    "statlog": statlog,
    "raw_file_md5_after": raw_hash_after,
    "raw_file_md5_qc": qc_hash,
}
(OUT / "analysis_results.json").write_text(json.dumps(out, indent=2, default=str))
print(f"[save] full statlog -> {OUT / 'analysis_results.json'}")
print(f"[hash] raw file md5 after analysis: {raw_hash_after} "
      f"(unchanged: {raw_hash_after == qc_hash})")
print("[done]")
