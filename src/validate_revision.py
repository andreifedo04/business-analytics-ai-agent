"""Run the revised pipeline in an isolated LOCAL copy and compare stored outputs.

Uses the invoking interpreter for every child. Never replaces repository results
or the raw file. Optional --record writes NEW evidence only. No Git operations.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from check_submission import BASELINE_SHA256, RAW_REL, check_hash, CheckFailure

SCRIPTS = ["src/analysis_home_advantage.py", "src/autonomous/01_qc_data.py",
           "src/autonomous/02_analysis_home_advantage.py", "src/verification_independent.py"]
OUTPUTS = ["data/derived/matches_core.csv", "results/outcome_counts.csv", "results/goals_summary.csv",
           "results/test_results.csv", "results/sots_summary.csv", "results/sensitivity_excluded_matches.csv",
           "results/sensitivity_tie_candidates.csv", "results/sensitivity_summary.csv",
           "results/chart1_outcome_counts.png", "results/chart2_means_goals_sot.png",
           "results/chart3_goal_diff_histogram.png", "results/chart4_sot_boxplots.png",
           "results/autonomous/qc_summary.json", "results/autonomous/analysis_results.json",
           "results/autonomous/per_team_home_away.csv", "results/autonomous/performance_variables.csv",
           "results/autonomous/robustness_summary.csv", "results/verification/independent_verification.json",
           "results/verification/independent_verification.md"]


def equivalent(a, b):
    if type(a) is bool or type(b) is bool:
        return type(a) is type(b) and a == b
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(equivalent(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(equivalent(x,y) for x,y in zip(a,b))
    if isinstance(a, str) != isinstance(b, str):
        return False
    if a == b:
        return True
    if isinstance(a, (int, float, str)) and isinstance(b, (int, float, str)):
        try:
            x, y = float(a), float(b)
            return math.isfinite(x) and math.isfinite(y) and math.isclose(x,y,abs_tol=1e-12,rel_tol=1e-9)
        except (ValueError, TypeError):
            pass
    return False


def compare(a, b):
    if a.read_bytes() == b.read_bytes():
        return "identical"
    if a.suffix == ".csv":
        with a.open(newline="", encoding="utf-8-sig") as f:
            aa = list(csv.reader(f))
        with b.open(newline="", encoding="utf-8-sig") as f:
            bb = list(csv.reader(f))
        if equivalent(aa, bb):
            return "numeric-equivalent"
    elif a.suffix == ".json":
        if equivalent(json.loads(a.read_text()), json.loads(b.read_text())):
            return "numeric-equivalent"
    return "DIFFERENT - review"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--record", action="store_true", help="create evidence/final_validation/ (must not exist)")
    args = parser.parse_args()
    root = args.root.resolve()
    log_dir = root / "evidence/final_validation" if args.record else None
    summary = []
    def say(message):
        print(message, flush=True); summary.append(message)
    def finish(code):
        if log_dir is not None:
            (log_dir / "summary.txt").write_text("\n".join(summary) + "\n")
        return code
    if log_dir is not None:
        if log_dir.exists():
            print("Refusing to overwrite previous evidence/final_validation/. Rename it before recording a new run.")
            return 1
        log_dir.mkdir(parents=True)
    try:
        say("LOCAL REVISION VALIDATION (not the original OpenCode run)")
        from datetime import datetime, timezone
        say("UTC: " + datetime.now(timezone.utc).isoformat())
        say("Python: " + sys.version.replace("\n", " "))
        say("Interpreter: " + ("project .venv" if Path(sys.prefix).resolve() == (root / ".venv").resolve() else "external to project .venv"))
        for package in ("numpy", "pandas", "scipy", "statsmodels", "matplotlib"):
            say(f"{package}: {importlib.metadata.version(package)}")
        check_hash(root / RAW_REL, BASELINE_SHA256)
        say("[OK] original SHA-256 before execution: " + BASELINE_SHA256)
        with tempfile.TemporaryDirectory(prefix="local-revision-") as directory:
            temp = Path(directory)
            shutil.copytree(root / "src", temp / "src", ignore=shutil.ignore_patterns("__pycache__"))
            (temp / RAW_REL).parent.mkdir(parents=True)
            shutil.copy2(root / RAW_REL, temp / RAW_REL)
            check_hash(temp / RAW_REL, BASELINE_SHA256)
            env = dict(os.environ, MPLCONFIGDIR=str(temp / ".mplconfig"))
            def run(script, cwd, label):
                proc = subprocess.run([sys.executable, script], cwd=cwd, env=env, text=True, capture_output=True)
                # New logs: local path redaction, explicitly not byte-identical originals.
                text = (proc.stdout + "\n[stderr]\n" + proc.stderr).replace(str(temp), "<isolated-copy>").replace(str(root), "<project-root>")
                if log_dir is not None:
                    (log_dir / (label + ".log")).write_text(text)
                say(f"{label}: exit {proc.returncode}; stdout {len(proc.stdout.splitlines())} lines; stderr {len(proc.stderr.splitlines())} lines")
                if proc.returncode != 0:
                    say("[FAIL] " + text[-2000:]); raise CheckFailure(label + " failed")
                return proc.stdout
            # Inspect the existing live files before generating anything in the copy.
            for line in run("src/check_submission.py", root, "00_live_checker").splitlines():
                say(line)
            for number, script in enumerate(SCRIPTS, 1):
                run(script, temp, f"{number:02d}_{Path(script).stem}")
            for line in run("src/check_submission.py", temp, "05_regenerated_checker").splitlines():
                say(line)
            tally = {"identical":0, "numeric-equivalent":0, "DIFFERENT - review":0}
            for name in OUTPUTS:
                result = compare(root / name, temp / name)
                tally[result] += 1
                say(f"{result}: {name}")
            say("Comparison tolerances: abs 1e-12 or rel 1e-9; structural/non-numeric differences require review.")
            say("Output summary: " + json.dumps(tally, sort_keys=True))
            check_hash(temp / RAW_REL, BASELINE_SHA256)
            check_hash(root / RAW_REL, BASELINE_SHA256)
            say("[OK] raw SHA-256 unchanged in both copies; no results copied back")
            if tally["DIFFERENT - review"]:
                say("[REVIEW REQUIRED] differences were not silently accepted")
                return finish(1)
        say("[PASS] local computational reproduction; not external data validation or OpenCode skill invocation")
        return finish(0)
    except (CheckFailure, OSError, KeyError, ValueError, importlib.metadata.PackageNotFoundError) as exc:
        say(f"[FAIL] {exc}")
        try:
            check_hash(root / RAW_REL, BASELINE_SHA256)
            say("[OK] original raw SHA-256 still matches")
        except Exception as hash_exc:
            say(f"[STOP] original raw integrity could not be verified: {hash_exc}")
        return finish(1)


if __name__ == "__main__":
    raise SystemExit(main())
