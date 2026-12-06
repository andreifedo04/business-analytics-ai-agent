"""Read-only pre-submission checks; run locally, not through an unapproved model.

Checks a fixed baseline checksum, domain rules, and selected live result files.
This does not replace the original OpenCode independent-verification script.
The calculation uses Python statistics and SciPy distribution/rank routines.
Synthetic self-tests do not read the project's raw dataset.
"""
from __future__ import annotations

import argparse
import csv
from collections import Counter
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import statistics
import tempfile

BASELINE_SHA256 = "3e3a8352f9ada6789c508d6ca184424421fed56a30400904a4a327c583407e62"
RAW_REL = Path("data/raw/premier_league_2025_26.csv")
CORE = ("HomeTeam", "AwayTeam", "FTHG", "FTAG", "FTR", "HST", "AST")


class CheckFailure(Exception):
    pass


def require(condition, message):
    if not condition:
        raise CheckFailure(message)


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check_hash(path, expected):
    actual = digest(path)
    require(actual == expected, "SHA-256 mismatch; stop before analysis")
    return actual


def load_matches(path, expected_hash, team_count=20, column_count=132):
    check_hash(path, expected_hash)
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader, [])
        require(len(header) == column_count, "raw header width differs from expected")
        require(len(set(header)) == len(header), "duplicate column names")
        require(set(CORE + ("Div", "Date")) <= set(header), "required fields missing")
        rows = []
        for number, cells in enumerate(reader, 2):
            require(len(cells) == len(header), f"row {number}: width mismatch")
            row = dict(zip(header, cells))
            require(row["Div"] == "E0", f"row {number}: wrong division")
            try:
                date = datetime.strptime(row["Date"], "%d/%m/%Y").date()
            except ValueError as exc:
                raise CheckFailure(f"row {number}: invalid date") from exc
            require(datetime(2025, 8, 15).date() <= date <= datetime(2026, 5, 24).date(),
                    f"row {number}: date outside season")
            require(bool(row["HomeTeam"].strip() and row["AwayTeam"].strip()),
                    f"row {number}: missing club")
            require(row["HomeTeam"] != row["AwayTeam"], f"row {number}: club plays itself")
            core = {key: row[key] for key in CORE}
            for key in ("FTHG", "FTAG", "HST", "AST"):
                try:
                    core[key] = int(row[key])
                except ValueError as exc:
                    raise CheckFailure(f"row {number}: {key} is not an integer") from exc
                require(core[key] >= 0, f"row {number}: negative {key}")
            outcome = "H" if core["FTHG"] > core["FTAG"] else "A" if core["FTHG"] < core["FTAG"] else "D"
            require(core["FTR"] == outcome, f"row {number}: FTR contradicts score")
            rows.append(core)
    teams = {r[k] for r in rows for k in ("HomeTeam", "AwayTeam")}
    fixtures = [(r["HomeTeam"], r["AwayTeam"]) for r in rows]
    require(len(teams) == team_count, "wrong number of clubs")
    require(len(rows) == team_count * (team_count - 1), "wrong number of matches")
    require(len(set(fixtures)) == len(fixtures), "duplicate ordered fixture")
    require(set(fixtures) == {(h, a) for h in teams for a in teams if h != a},
            "incomplete double round-robin")
    for key in ("HomeTeam", "AwayTeam"):
        counts = Counter(r[key] for r in rows)
        require(all(counts[t] == team_count - 1 for t in teams), "unbalanced team role counts")
    check_hash(path, expected_hash)
    return rows


def numeric(label, actual, expected, decimals=None, tolerance=None):
    try:
        a, b = float(actual), float(expected)
    except (TypeError, ValueError) as exc:
        raise CheckFailure(f"{label}: non-numeric or missing result") from exc
    require(math.isfinite(a) and math.isfinite(b), f"{label}: non-finite result")
    if decimals is not None:
        ok = abs(a - b) <= 0.5 * 10 ** (-decimals) + 1e-12
    elif tolerance is not None:
        ok = abs(a - b) <= tolerance
    else:
        ok = math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
    require(ok, f"{label}: stored {a:.12g}, recomputed {b:.12g}")


def paired(values):
    from scipy import stats
    n = len(values)
    mean, sd = statistics.mean(values), statistics.stdev(values)
    require(sd > 0, "zero variance: paired t-test undefined")
    se = sd / math.sqrt(n)
    t = mean / se
    critical = stats.t.ppf(0.975, n - 1)
    return dict(n=n, mean=mean, sd=sd, se=se, t=t, df=n - 1,
                p_one=float(stats.t.sf(t, n - 1)),
                p_two=float(2 * stats.t.sf(abs(t), n - 1)),
                cohens_d=mean / sd,
                ci_normal=(mean - 1.96 * se, mean + 1.96 * se),
                ci_t=(mean - critical * se, mean + critical * se))


def rank_sums(values):
    # Average ranks for tied absolute nonzero differences, without SciPy ranks.
    nz = sorted((abs(x), x) for x in values if x)
    plus = minus = 0.0
    tie_term = 0
    i = 0
    while i < len(nz):
        j = i + 1
        while j < len(nz) and nz[j][0] == nz[i][0]:
            j += 1
        rank = (i + 1 + j) / 2
        for _, signed in nz[i:j]:
            if signed > 0:
                plus += rank
            else:
                minus += rank
        tie_term += (j-i)**3 - (j-i)
        i = j
    n = len(nz)
    require(n > 0, "no nonzero Wilcoxon pairs")
    stat = min(plus, minus)
    var = n*(n+1)*(2*n+1)/24 - tie_term/48
    require(var > 0, "invalid rank variance")
    # The independent historical verifier uses a continuity correction of 0.5.
    delta = stat - n*(n+1)/4
    z = (delta + 0.5 if delta < 0 else delta - 0.5) / math.sqrt(var)
    return dict(t_plus=plus, t_minus=minus, statistic_two_sided=stat,
                n_zero=len(values)-n, n_nonzero=n,
                p_two_normal_approx=math.erfc(abs(z)/math.sqrt(2)))


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def by_key(path, key):
    rows = csv_rows(path)
    require(len({r[key] for r in rows}) == len(rows), f"{path.name}: duplicate {key}")
    return {r[key]: r for r in rows}


def select_test(rows, test, prefix):
    matches = [r for r in rows if r["test"] == test and r["comparison"].startswith(prefix)]
    require(len(matches) == 1, f"test_results.csv: expected one {test} / {prefix} row")
    return matches[0]


def check_mean_file(path, expected):
    rows = by_key(path, "metric")
    for key, value in expected.items():
        numeric(f"{path.name}: {key}", rows[key]["value"], value, decimals=4)


def check_supervised(root, rows):
    from scipy import stats
    result_dir = root / "results"
    counts = Counter(r["FTR"] for r in rows)
    outcome = by_key(result_dir / "outcome_counts.csv", "outcome")
    require(set(outcome) == {"H", "D", "A"}, "outcome categories differ")
    for code in ("H", "D", "A"):
        numeric(f"outcome {code} count", outcome[code]["count"], counts[code], tolerance=0)
        numeric(f"outcome {code} share", outcome[code]["pct"], 100*counts[code]/len(rows), decimals=2)
    tests = csv_rows(result_dir / "test_results.csv")
    require(len(tests) == 5, "unexpected number of supervised test rows")
    computed = {}
    for name, h, a, file, home_label, away_label in (
        ("goals", "FTHG", "FTAG", "goals_summary.csv", "mean_home_goals_FTHG", "mean_away_goals_FTAG"),
        ("sot", "HST", "AST", "sots_summary.csv", "mean_home_sot_HST", "mean_away_sot_AST"),
    ):
        d = [r[h] - r[a] for r in rows]
        v = paired(d)
        w = rank_sums(d)
        w_one = stats.wilcoxon(d, alternative="greater")
        w_two = stats.wilcoxon(d, alternative="two-sided")
        expected = {home_label: statistics.mean(r[h] for r in rows), away_label: statistics.mean(r[a] for r in rows),
                    "mean_diff_home_minus_away": v["mean"],
                    "ci95_lower_diff_two_sided": v["ci_normal"][0],
                    "ci95_upper_diff_two_sided": v["ci_normal"][1]}
        if name == "sot":
            expected["cohens_d_paired"] = v["cohens_d"]
        check_mean_file(result_dir / file, expected)
        t_row = select_test(tests, "paired t-test", f"{h} - {a}")
        for key, value, dp in (
            ("statistic_one_sided", v["t"], 4), ("statistic_two_sided", v["t"], 4),
            ("p_one_sided_greater", v["p_one"], 6), ("p_two_sided", v["p_two"], 6),
            ("effect_value", v["cohens_d"], 4), ("ci95_lower_two_sided", v["ci_normal"][0], 4),
            ("ci95_upper_two_sided", v["ci_normal"][1], 4),
        ):
            numeric(f"{name} t-test {key}", t_row[key], value, decimals=dp)
        require(t_row["effect_size"] == "cohens_d_paired" and t_row["statistic_label"] == "t",
                f"{name}: t-test labels differ")
        w_row = select_test(tests, "wilcoxon signed-rank", f"{h} - {a}")
        numeric(f"{name} Wilcoxon T+", w_row["statistic_one_sided"], w["t_plus"], tolerance=0)
        numeric(f"{name} Wilcoxon two-sided statistic", w_row["statistic_two_sided"], w["statistic_two_sided"], tolerance=0)
        numeric(f"{name} Wilcoxon p greater", w_row["p_one_sided_greater"], w_one.pvalue, decimals=6)
        numeric(f"{name} Wilcoxon p two-sided", w_row["p_two_sided"], w_two.pvalue, decimals=6)
        require("one-sided" in w_row["statistic_label"] and "two-sided" in w_row["statistic_label"],
                "Wilcoxon sidedness not explicit")
        require(all(not w_row[k] for k in ("effect_size", "effect_value", "effect_applies_to", "ci95_lower_two_sided", "ci95_upper_two_sided", "ci95_parameter")),
                "Wilcoxon row incorrectly contains a t-test effect size or CI")
        computed[name] = (v, w, float(w_two.pvalue))
    k, n = counts["H"], counts["H"] + counts["A"]
    b = stats.binomtest(k, n, p=0.5)
    b1 = stats.binomtest(k, n, p=0.5, alternative="greater")
    ci = b.proportion_ci(0.95)
    b_row = select_test(tests, "exact binomial", "home wins among decided matches")
    for key, value, dp in (("statistic_one_sided", k, 0), ("statistic_two_sided", k, 0),
                           ("p_two_sided", b.pvalue, 6), ("p_one_sided_greater", b1.pvalue, 6),
                           ("effect_value", k/n, 4), ("ci95_lower_two_sided", ci.low, 4),
                           ("ci95_upper_two_sided", ci.high, 4)):
        numeric(f"binomial {key}", b_row[key], value, decimals=dp)
    # Same approved top-five rule. Do not select different matches at ties.
    ranked = sorted(rows, key=lambda r: (-abs(r["FTHG"]-r["FTAG"]), r["HomeTeam"], r["AwayTeam"]))
    excluded = ranked[:5]
    key = lambda r: (r["HomeTeam"], r["AwayTeam"])
    excluded_keys = {key(r) for r in excluded}
    stored_excluded = csv_rows(result_dir / "sensitivity_excluded_matches.csv")
    require([key(r) for r in stored_excluded] == [key(r) for r in excluded], "sensitivity exclusion differs")
    for actual, expected in zip(stored_excluded, excluded):
        for field in ("FTHG", "FTAG"):
            numeric(f"excluded match {field}", actual[field], expected[field], tolerance=0)
    boundary = abs(excluded[-1]["FTHG"]-excluded[-1]["FTAG"])
    tied = {key(r): key(r) in excluded_keys for r in rows if abs(r["FTHG"]-r["FTAG"]) == boundary}
    stored_tied = csv_rows(result_dir / "sensitivity_tie_candidates.csv")
    require(len(stored_tied) == len(tied), "wrong sensitivity tie count")
    require(all(r["selected_for_exclusion"] in ("True", "False") for r in stored_tied), "bad tie selection flag")
    require({key(r): r["selected_for_exclusion"] == "True" for r in stored_tied} == tied, "sensitivity tie membership differs")
    remain = [r["FTHG"]-r["FTAG"] for r in rows if key(r) not in excluded_keys]
    s = paired(remain)
    sens = by_key(result_dir / "sensitivity_summary.csv", "metric")
    for column, current in (("all_380_matches", computed["goals"][0]), ("sensitivity_375", s)):
        for metric, value, dp in (("n_matches", current["n"], 0), ("mean_goal_diff", current["mean"], 4),
                                  ("t_statistic", current["t"], 4), ("cohens_d_paired", current["cohens_d"], 4),
                                  ("ci95_lower_two_sided", current["ci_normal"][0], 4), ("ci95_upper_two_sided", current["ci_normal"][1], 4)):
            numeric(f"sensitivity {column} {metric}", sens[metric][column], value, decimals=dp)
        for metric, value in (("p_two_sided", current["p_two"]), ("p_one_sided_home_gt_away", current["p_one"])):
            numeric(f"sensitivity {column} {metric}", sens[metric][column], float(f"{value:.4g}"), tolerance=1e-12)
    print("[OK] live supervised CSVs: outcomes, means, t-tests, Wilcoxon labels/ranks/p-values, binomial CI, sensitivity selection/results")
    return computed


def check_other_results(root, rows, computed):
    result_dir = root / "results"
    auto = json.loads((result_dir / "autonomous/analysis_results.json").read_text())
    qc = json.loads((result_dir / "autonomous/qc_summary.json").read_text())
    ver = json.loads((result_dir / "verification/independent_verification.json").read_text())
    counts = Counter(r["FTR"] for r in rows)
    for key, value in (("n_matches", len(rows)), ("home_wins", counts["H"]), ("draws", counts["D"]), ("away_wins", counts["A"]),
                       ("mean_home_goals", statistics.mean(r["FTHG"] for r in rows)),
                       ("mean_away_goals", statistics.mean(r["FTAG"] for r in rows)),
                       ("mean_gd", computed["goals"][0]["mean"])):
        numeric(f"autonomous descriptive {key}", auto["descriptive"][key], value)
    def stat(prefix):
        entries = [r["result"] for r in auto["statlog"] if r["name"].startswith(prefix)]
        require(len(entries) == 1, f"autonomous statlog: missing or duplicate {prefix}")
        return entries[0]
    t = stat("PRIMARY: one-sample t-test of match goal difference")
    v = computed["goals"][0]
    for k, expected in (("t", v["t"]), ("p", v["p_two"]), ("mean_gd", v["mean"])):
        numeric(f"autonomous primary {k}", t[k], expected)
    for i, expected in enumerate(v["ci_t"]):
        numeric(f"autonomous t CI {i}", t["ci95"][i], expected)
    w = stat("PRIMARY (robust): one-sample Wilcoxon")
    numeric("autonomous goals Wilcoxon statistic", w["statistic"], computed["goals"][1]["statistic_two_sided"], tolerance=0)
    numeric("autonomous goals Wilcoxon p", w["p"], computed["goals"][2], tolerance=1e-6)
    # Autonomous historical library version may differ; p tolerance is explicit.
    for key, value in (("n_rows_data", len(rows)), ("n_columns_raw", 132), ("n_columns_incl_derived", 133), ("n_teams", 20), ("unparsable_dates", 0), ("duplicate_fixture_rows", 0)):
        numeric(f"QC {key}", qc[key], value, tolerance=0)
    require(not qc["teams_not_19_home"] and not qc["teams_not_19_away"], "QC reports team imbalance")
    with (root / RAW_REL).open("rb") as stream:
        md5 = hashlib.file_digest(stream, "md5").hexdigest()
    require(qc["raw_file_md5"] == auto["raw_file_md5_after"] == auto["raw_file_md5_qc"] == md5,
            "stored MD5 references disagree")
    for name, (v, w, _) in computed.items():
        for key, expected in v.items():
            if key.startswith("ci_"):
                for i, value in enumerate(expected):
                    numeric(f"independent {name} {key}[{i}]", ver[f"t_{name}"][key][i], value)
            else:
                numeric(f"independent {name} {key}", ver[f"t_{name}"][key], expected)
        for key, expected in w.items():
            numeric(f"independent {name} Wilcoxon {key}", ver[f"wilcoxon_{name}"][key], expected)
    require(ver["n_checks"] == 47 and ver["n_disagreements"] == 2, "historical verification summary differs")
    print("[OK] live autonomous QC, primary statistics and independent-verification JSON (selected quantities)")


def validate(root):
    raw = root / RAW_REL
    rows = load_matches(raw, BASELINE_SHA256)
    print(f"[OK] SHA-256 {BASELINE_SHA256}; {len(rows)} matches, 132 raw columns, 20 clubs, 19 matches per role; score/result and fixture rules")
    computed = check_supervised(root, rows)
    check_other_results(root, rows, computed)
    # Negative test using temporary copies, never the source data/results.
    with tempfile.TemporaryDirectory(prefix="checker-negative-") as temp:
        temp = Path(temp)
        raw_copy = temp / "copy.csv"
        raw_copy.write_bytes(raw.read_bytes() + b"\n")
        expect_failure(lambda: check_hash(raw_copy, BASELINE_SHA256), "altered temporary raw copy")
        source = root / "results/goals_summary.csv"
        altered = temp / "goals_summary.csv"
        original = csv_rows(source)
        for row in original:
            if row["metric"] == "mean_diff_home_minus_away":
                row["value"] = str(float(row["value"]) + 0.1)
        with altered.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["metric", "value"])
            writer.writeheader(); writer.writerows(original)
        expect_failure(lambda: check_mean_file(altered, {"mean_diff_home_minus_away": computed["goals"][0]["mean"]}),
                       "altered temporary headline result")
    check_hash(raw, BASELINE_SHA256)
    print("[PASS] selected computational and integrity checks; not external or methodological validation")


def expect_failure(action, label):
    try:
        action()
    except CheckFailure as exc:
        print(f"[OK] negative test rejected {label}: {exc}")
    else:
        raise CheckFailure(f"negative test failed to reject {label}")


def self_test():
    # Explicitly invented data: four synthetic clubs, 12 fixtures, 9 columns.
    print("SYNTHETIC SELF-TEST ONLY - no project raw data or workbook accessed")
    with tempfile.TemporaryDirectory(prefix="checker-synthetic-") as directory:
        temp = Path(directory)
        path = temp / "synthetic.csv"
        teams = ["Synthetic A", "Synthetic B", "Synthetic C", "Synthetic D"]
        fields = ["Div", "Date", *CORE]
        rows = []
        for i, (h, a) in enumerate((h, a) for h in teams for a in teams if h != a):
            hg, ag = (i*3+1)%5, (i*2)%4
            rows.append(dict(Div="E0", Date="01/10/2025", HomeTeam=h, AwayTeam=a,
                             FTHG=hg, FTAG=ag, FTR="H" if hg>ag else "A" if hg<ag else "D", HST=hg+2, AST=ag+1))
        def save(target, values):
            with target.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fields)
                writer.writeheader(); writer.writerows(values)
        save(path, rows)
        h = digest(path)
        loaded = load_matches(path, h, team_count=4, column_count=9)
        print(f"[OK] valid synthetic round-robin accepted ({len(loaded)} fixtures)")
        altered = temp / "altered.csv"
        altered.write_bytes(path.read_bytes()+b"\n")
        expect_failure(lambda: check_hash(altered, h), "altered synthetic raw copy")
        wrong = [dict(r) for r in rows]; wrong[0]["FTR"] = "D" if wrong[0]["FTR"] != "D" else "H"
        bad_result = temp / "wrong_result.csv"; save(bad_result, wrong)
        expect_failure(lambda: load_matches(bad_result, digest(bad_result), 4, 9), "score/result mismatch with valid checksum")
        wrong = [dict(r) for r in rows]; wrong[-1] = dict(wrong[0])
        bad_fixture = temp / "wrong_fixture.csv"; save(bad_fixture, wrong)
        expect_failure(lambda: load_matches(bad_fixture, digest(bad_fixture), 4, 9), "duplicate fixture with valid checksum")
        d = [r["FTHG"]-r["FTAG"] for r in loaded]
        mean = statistics.mean(d)
        out = temp / "goals_summary.csv"
        out.write_text(f"metric,value\nmean_diff_home_minus_away,{mean:.4f}\n")
        check_mean_file(out, {"mean_diff_home_minus_away": mean})
        print("[OK] correctly rounded synthetic headline accepted")
        out.write_text(f"metric,value\nmean_diff_home_minus_away,{mean+0.1:.4f}\n")
        expect_failure(lambda: check_mean_file(out, {"mean_diff_home_minus_away": mean}), "corrupted synthetic headline")
        check_hash(path, h)
        r = rank_sums([1, 1, -2, 0])
        require(r["t_plus"] == 3 and r["t_minus"] == 3 and r["n_zero"] == 1, "rank ties test failed")
        print("[OK] tied signed ranks and zero handling")
        print("[PASS] synthetic self-test; live project checks and OpenCode skill invocation are separate")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--self-test", action="store_true", help="use synthetic fixtures only")
    args = parser.parse_args()
    try:
        if args.self_test:
            self_test()
        else:
            validate(args.root.resolve())
    except (CheckFailure, OSError, ValueError, KeyError) as exc:
        print(f"[FAIL] {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
