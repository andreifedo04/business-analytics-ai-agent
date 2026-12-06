"""
Autonomous analysis: Data QC for Premier League 2025/26
Question: "Is home advantage significant in the 2025/26 Premier League, and how is it reflected in match performance?"

Step 1 of the analysis plan. Verifies dataset integrity and completeness before any
statistics are computed. Does NOT modify anything in data/raw/.

Outputs:
- results/autonomous/qc_summary.json
- console log of row counts and reasons for every drop (AGENTS.md rule 2)
"""

import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

SEED_NOTE = "No randomness used in this script."

RAW = Path("data/raw/premier_league_2025_26.csv")
OUT = Path("results/autonomous")
OUT.mkdir(parents=True, exist_ok=True)

# Record file hash so we can prove the raw file was never altered
def md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()

raw_hash_before = md5(RAW)

# ---------------------------------------------------------------- load
# NOTE: the file has a BOM, so the first column reads as "\ufeffDiv" unless
# encoding="utf-8-sig" is used.
df = pd.read_csv(RAW, encoding="utf-8-sig")
print(f"[load] rows read from data/raw/: {len(df)} (reason: initial full read)")

# Column sanity: expected football-data.co.uk E0 format
expected_core = ["Date", "Time", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "FTR",
                 "HTHG", "HTAG", "HTR", "Referee", "HS", "AS", "HST", "AST",
                 "HF", "AF", "HC", "AC", "HY", "AY", "HR", "AR"]
missing_cols = [c for c in expected_core if c not in df.columns]
print(f"[schema] expected core columns missing: {missing_cols if missing_cols else 'none'}")
print(f"[schema] total columns in file: {df.shape[1]}")

# ---------------------------------------------------------------- date parsing
# Capture the raw-file column count BEFORE adding any derived columns
# (mistake #3 in agent_mistakes.md: the summary previously reported
# df.shape[1] after DateParsed was added, i.e. 133, mislabelled as the
# raw file's column count; the raw CSV has 132).
n_columns_raw = int(df.shape[1])
df["DateParsed"] = pd.to_datetime(df["Date"], format="%d/%m/%Y", errors="coerce")
n_columns_incl_derived = int(df.shape[1])  # raw + DateParsed
n_unparsed = int(df["DateParsed"].isna().sum())
print(f"[dates] unparsable dates: {n_unparsed} (reason: format %d/%m/%Y)")
if n_unparsed:
    sys.exit("Stopping: unparsable dates would corrupt season-split analyses.")

# ---------------------------------------------------------------- duplicates
dup_key = df.duplicated(subset=["DateParsed", "HomeTeam"], keep=False)
print(f"[duplicates] rows sharing (date, home team) with another row: {int(dup_key.sum())} "
      f"(reason: fixture-level duplicate check)")

# ---------------------------------------------------------------- team balance
teams_home = df["HomeTeam"].value_counts()
teams_away = df["AwayTeam"].value_counts()
all_teams = sorted(set(df["HomeTeam"]) | set(df["AwayTeam"]))
balance = pd.DataFrame({"home_games": teams_home, "away_games": teams_away}).fillna(0).astype(int)
print(f"[teams] distinct teams: {len(all_teams)}")
print(f"[teams] teams with != 19 home games: "
      f"{list(balance.index[balance['home_games'] != 19]) or 'none'}")
print(f"[teams] teams with != 19 away games: "
      f"{list(balance.index[balance['away_games'] != 19]) or 'none'}")

# ---------------------------------------------------------------- missingness
key_cols = ["FTHG", "FTAG", "FTR", "HTHG", "HTAG", "HS", "AS", "HST", "AST",
            "HF", "AF", "HC", "AC", "HY", "AY", "HR", "AR", "AvgH", "AvgD", "AvgA"]
missingness = {c: int(df[c].isna().sum()) for c in key_cols}
print(f"[missingness] missing values in analysis columns: "
      f"{ {k: v for k, v in missingness.items() if v > 0} or 'none' }")

# ---------------------------------------------------------------- season span
print(f"[span] first match: {df['DateParsed'].min().date()}, last match: {df['DateParsed'].max().date()}")
print(f"[span] matchweeks present: {df['Time'].notna().sum()} rows have kickoff times; "
      f"date range implies a full 380-match season if teams balanced (checked above)")

# ---------------------------------------------------------------- save QC summary
summary = {
    "raw_file_md5": raw_hash_before,
    "n_rows_data": int(len(df)),
    "n_columns_raw": n_columns_raw,  # original CSV columns (verified: 132 via csv.reader)
    "n_columns_incl_derived": n_columns_incl_derived,  # + DateParsed (133)
    "n_teams": len(all_teams),
    "team_list": all_teams,
    "unparsable_dates": n_unparsed,
    "duplicate_fixture_rows": int(dup_key.sum()),
    "teams_not_19_home": list(balance.index[balance["home_games"] != 19]),
    "teams_not_19_away": list(balance.index[balance["away_games"] != 19]),
    "missingness_key_columns": missingness,
    "first_match_date": str(df["DateParsed"].min().date()),
    "last_match_date": str(df["DateParsed"].max().date()),
    "random_seed_note": SEED_NOTE,
}
(OUT / "qc_summary.json").write_text(json.dumps(summary, indent=2))
print(f"[save] QC summary -> {OUT / 'qc_summary.json'}")
print(f"[hash] md5 of raw file recorded: {raw_hash_before}")

# team list printed for downstream scripting
print("[teams]", all_teams)
