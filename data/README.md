# data/README.md — Dataset documentation

## Overview

| Item | Value |
|---|---|
| File | `data/raw/premier_league_2025_26.csv` |
| Source | football-data.co.uk (official column definitions from `https://www.football-data.co.uk/notes.txt`) |
| Rows (matches) | 380 |
| Columns | 132 |
| Division | `E0` (English Premier League) — constant in every row |
| Season span | 15 Aug 2025 – 24 May 2026 (dd/mm/yyyy), complete 20-team double round-robin |

**Rules for this folder:** files in `data/raw/` are never modified (AGENTS.md rule 1). Cleaned subsets go to `data/derived/`.

## Source and download

| Item | Detail |
|---|---|
| Publisher | [Football-Data.co.uk](https://www.football-data.co.uk/) |
| Dataset | English Premier League 2025/26, division `E0` — results, match statistics and odds |
| Landing page | <https://www.football-data.co.uk/englandm.php> |
| Download steps | Open the landing page, select the **2025/26** season, download the **`E0` CSV**, and save it as `data/raw/premier_league_2025_26.csv` |
| Direct path (if offered) | `https://www.football-data.co.uk/mmz4281/2526/E0.csv` — the site sometimes redirects; use the landing page if it does not download |
| Project access date | The file is in use from 15 November 2026 in the project record; the original download timestamp was not recorded |
| Integrity check | MD5 `e7cf36c12c5d48d02c66516b36b3b417` (380 data rows; 132 columns) |

The raw CSV is **read-only** for this project. If it is downloaded again, confirm the MD5 matches before rerunning the analyses; if Football-Data.co.uk has revised the file, results may differ.

## Redistribution status — publication decision required

The raw CSV is included **locally** so the analysis is reproducible. That does not establish a right to publish it. **Free academic access is not the same as permission to redistribute.** Before making the GitHub repository public, choose and record one of these options:

1. **Redistribute with permission/attribution** — confirm Football-Data.co.uk's terms allow public redistribution, then keep the CSV and add the required attribution.
2. **Do not redistribute the raw file** — remove `data/raw/premier_league_2025_26.csv` from the public repository, keep these download instructions and the MD5, and treat the raw file as a local prerequisite. Check whether `data/derived/matches_core.csv` is also covered by the source terms before publishing it.
3. **Keep the repository private** — if the course permits a private repository, the raw file can remain for the instructor.

The author has decided to **include** the raw CSV in the first local commit so the analysis is reproducible. **Redistribution permission has not been independently confirmed**, and attribution to Football-Data.co.uk does **not** by itself grant permission to redistribute the file. If the repository is later made public, the author must either confirm the source's terms or remove the raw CSV from the public copy. The rest of the repository (scripts, results, reports) can be published independently of the raw CSV, but the scripts need the CSV at the path above to run.


## Reading notes (verified by inspection)

- The file starts with a **UTF-8 BOM**: the first header field is `\ufeffDiv`, not `Div`. Read with `encoding="utf-8-sig"` in pandas.
- Dates are `dd/mm/yyyy` strings; parse with `dayfirst=True`. (The official key says `dd/mm/yy`, but this file uses 4-digit years.)
- Missing odds are **structural**: some bookmakers simply do not cover every match. See missing counts below.

Missing values are reported as **blank cells out of 380 rows** (counted directly from the CSV).

---

## Group 1 — Match metadata

| Column | Meaning | Unit / values | Missing |
|---|---|---|---|
| `Div` | League division | `E0` (Premier League) | 0 |
| `Date` | Match date | dd/mm/yyyy string | 0 |
| `Time` | Kick-off time of match | HH:MM (24-hour) | 0 |
| `HomeTeam` | Home team name | Text (e.g. `Liverpool`, `Manchester United`) | 0 |
| `AwayTeam` | Away team name | Text | 0 |

## Group 2 — Full-time results

| Column | Meaning | Unit / values | Missing |
|---|---|---|---|
| `FTHG` | Full-time home team goals | Integer goals (0–…) | 0 |
| `FTAG` | Full-time away team goals | Integer goals (0–…) | 0 |
| `FTR` | Full-time result | `H` = home win, `D` = draw, `A` = away win | 0 |

## Group 3 — Half-time results

| Column | Meaning | Unit / values | Missing |
|---|---|---|---|
| `HTHG` | Half-time home team goals | Integer goals | 0 |
| `HTAG` | Half-time away team goals | Integer goals | 0 |
| `HTR` | Half-time result | `H` / `D` / `A` | 0 |

## Group 4 — Officials and match statistics

All integer counts, per match, split home (`H*`) / away (`A*`).

| Column | Meaning | Unit / values | Missing |
|---|---|---|---|
| `Referee` | Match referee | Text (e.g. `A Taylor`) | 0 |
| `HS` / `AS` | Home / away team shots | Integer count | 0 |
| `HST` / `AST` | Home / away team shots **on target** | Integer count | 0 |
| `HF` / `AF` | Home / away team fouls committed | Integer count | 0 |
| `HC` / `AC` | Home / away team corners | Integer count | 0 |
| `HY` / `AY` | Home / away team yellow cards | Integer count | 0 |
| `HR` / `AR` | Home / away team red cards | Integer count | 0 |

*Source caveat (from official notes):* for English games, a second yellow leading to a red is **not** counted as a yellow card (unlike European games). Card columns are therefore not directly comparable with European-league data.

## Group 5 — Opening 1X2 (win/draw/lose) odds by bookmaker

All odds are **decimal odds** (European format: stake multiplier, e.g. `2.50` returns 2.5× stake on a win). Each bookmaker has three columns: `H` = home win, `D` = draw, `A` = away win. Official bookmaker key:

| Bookmaker columns | Bookmaker | Missing (per column) |
|---|---|---|
| `B365H`, `B365D`, `B365A` | Bet365 | 0 |
| `BFDH`, `BFDD`, `BFDA` | Betfred | 1 |
| `BMGMH`, `BMGMD`, `BMGMA` | BetMGM | 2 |
| `BVH`, `BVD`, `BVA` | BetVictor | 2 |
| `BWH`, `BWD`, `BWA` | Bet&Win | 0 |
| `CLH`, `CLD`, `CLA` | Coral | 98 |
| `LBH`, `LBD`, `LBA` | Ladbrokes | 94 |
| `PSH`, `PSD`, `PSA` | Pinnacle | 170 |
| `BFEH`, `BFED`, `BFEA` | Betfair Exchange | 20 |

## Group 6 — Opening market aggregate odds

| Column | Meaning | Unit / values | Missing |
|---|---|---|---|
| `MaxH`, `MaxD`, `MaxA` | Market **maximum** home/draw/away win odds | Decimal odds | 0 |
| `AvgH`, `AvgD`, `AvgA` | Market **average** home/draw/away win odds | Decimal odds | 0 |

*Note:* the official key does not state exactly which bookmakers constitute the "market" for Max/Avg — treat the composition as partially unverified; the definitions of maximum vs average are official.

## Group 7 — Opening over/under 2.5 goals odds

Odds on total match goals (`FTHG + FTAG`) being over or under 2.5. Decimal odds.

| Column | Meaning | Missing |
|---|---|---|
| `B365>2.5` | Bet365 over 2.5 goals odds | 0 |
| `B365<2.5` | Bet365 under 2.5 goals odds | 0 |
| `P>2.5`, `P<2.5` | Pinnacle over/under 2.5 odds | 170 |
| `Max>2.5`, `Max<2.5` | Market maximum over/under 2.5 odds | 0 |
| `Avg>2.5`, `Avg<2.5` | Market average over/under 2.5 odds | 0 |
| `BFE>2.5`, `BFE<2.5` | Betfair Exchange over/under 2.5 odds | 20 |

## Group 8 — Opening Asian handicap

The Asian handicap gives one team a virtual goal start; the market line is quoted as a **goal handicap from the home team's perspective** (e.g. `-1.5` = home must win by 2+).

| Column | Meaning | Unit / values | Missing |
|---|---|---|---|
| `AHh` | Market size of handicap (home team) | Goals, quarter-line values (e.g. `-1.5`, `-0.25`, `0.25`) | 1 |
| `B365AHH` / `B365AHA` | Bet365 Asian handicap home / away team odds | Decimal odds | 0 |
| `PAHH` / `PAHA` | Pinnacle Asian handicap home / away odds | Decimal odds | 170 |
| `MaxAHH` / `MaxAHA` | Market maximum AH home / away odds | Decimal odds | 0 |
| `AvgAHH` / `AvgAHA` | Market average AH home / away odds | Decimal odds | 0 |
| `BFEAHH` / `BFEAHA` | Betfair Exchange AH home / away odds | Decimal odds | 20 |

## Group 9 — Closing 1X2 odds

Same as Group 5 but collected just before kick-off ("closing" odds; official key: bookmaker code + `C`). Decimal odds.

| Bookmaker columns | Bookmaker | Missing (per column) |
|---|---|---|
| `B365CH`, `B365CD`, `B365CA` | Bet365 | 0 |
| `BFDCH`, `BFDCD`, `BFDCA` | Betfred | 8 |
| `BMGMCH`, `BMGMCD`, `BMGMCA` | BetMGM | 0 |
| `BVCH`, `BVCD`, `BVCA` | BetVictor | 8 |
| `BWCH`, `BWCD`, `BWCA` | Bet&Win | 0 |
| `CLCH`, `CLCD`, `CLCA` | Coral | 120 |
| `LBCH`, `LBCD`, `LBCA` | Ladbrokes | 99 |
| `PSCH`, `PSCD`, `PSCA` | Pinnacle | 170 |
| `MaxCH`, `MaxCD`, `MaxCA` | Market maximum | 0 |
| `AvgCH`, `AvgCD`, `AvgCA` | Market average | 0 |
| `BFECH`, `BFECD`, `BFECA` | Betfair Exchange | 22 |

## Group 10 — Closing over/under 2.5 goals odds

| Column | Meaning | Missing |
|---|---|---|
| `B365C>2.5`, `B365C<2.5` | Bet365 closing over/under 2.5 odds | 0 |
| `PC>2.5`, `PC<2.5` | Pinnacle closing over/under 2.5 odds | 170 |
| `MaxC>2.5`, `MaxC<2.5` | Market maximum closing over/under 2.5 | 0 |
| `AvgC>2.5`, `AvgC<2.5` | Market average closing over/under 2.5 | 0 |
| `BFEC>2.5`, `BFEC<2.5` | Betfair Exchange closing over/under 2.5 | 22 |

## Group 11 — Closing Asian handicap

| Column | Meaning | Unit / values | Missing |
|---|---|---|---|
| `AHCh` | Market closing handicap size (home team) | Goals, quarter-line values | 0 |
| `B365CAHH` / `B365CAHA` | Bet365 closing AH home / away odds | Decimal odds | 0 |
| `PCAHH` / `PCAHA` | Pinnacle closing AH home / away odds | Decimal odds | 170 |
| `MaxCAHH` / `MaxCAHA` | Market maximum closing AH home / away odds | Decimal odds | 0 |
| `AvgCAHH` / `AvgCAHA` | Market average closing AH home / away odds | Decimal odds | 0 |
| `BFECAHH` / `BFECAHA` | Betfair Exchange closing AH home / away odds | Decimal odds | 22 / 0 |

---

## Summary of data quality

- **Complete (0 missing):** all match metadata, results, half-time results, match statistics, referee, plus Bet365, Bet&Win, BetMGM (closing), and all `Max*`/`Avg*` market aggregates.
- **Partially missing (structural):** Pinnacle (`PS*`/`P*`, 170 rows missing everywhere), Coral (`CL*`, 98 opening / 120 closing), Ladbrokes (`LB*`, 94 opening / 99 closing), Betfair Exchange (`BFE*`, 20–22), Betfred and BetVictor (1–8 opening / 8 closing).
- **Verified facts:** 380 unique matches, 20 teams, complete season; no fully duplicated rows.
- **Known quirks:** UTF-8 BOM before `Div`; `dd/mm/yyyy` dates; English yellow-card counting rule; `Max*`/`Avg*` market composition not specified in official key (partially unverified).

*Last verified: 15 November 2026, by read-only inspection of the CSV and the official football-data.co.uk key (`notes.txt`). Source/download and redistribution section added 6 December 2026; it does not change the data description.*

---

## Lightweight data ontology (6 December 2026 revision)

The following describes the entities, roles and relations needed for the original question. It extends the existing column dictionary without changing the source file or the approved plan. The rules describe the intended 2025/26 E0 dataset; the new checks must be run locally against that file.

| Entity | Identity / properties | Relations |
|---|---|---|
| Season | Premier League 2025/26, division E0; date range | Contains matches; has 20 participating clubs |
| Club | Exact recorded `HomeTeam`/`AwayTeam` name within this season | Participates in matches in home and away roles |
| Match | Ordered pair (`HomeTeam`, `AwayTeam`) within the season; date | Belongs to one season; links two distinct clubs; has one full-time result |
| Match performance | Integer goals (`FTHG`, `FTAG`) and shots on target (`HST`, `AST`) | Counts are assigned to a role in the match, not a separate club-season observation |
| Match result | `FTR`: H, D or A | Determined by the sign of home goals minus away goals |
| Derived difference | Home count minus away count | One paired observation per match; zero is a valid tie, not missing |

### Invariants and their checks

`src/check_submission.py` makes the following rules executable without altering the raw file. Existing November and baseline evidence is in `results/autonomous/qc_summary.json`, `results/verification/` and `evidence/verification_summary.md`. The additional checks are proposed for the revised pipeline and have been tested with synthetic fixtures; the real-data revised rerun is a separate local action.

| Invariant | Check in `load_matches` or `validate` | Relation to original checks |
|---|---|---|
| Source bytes remain unchanged | SHA-256 against the independently recorded baseline, before and after the check | Strengthens MD5 comparison; negative test rejects an altered temporary copy |
| One row per fixture; raw width 132 | `csv.reader`, exact width on every row; unique field names | Avoids the derived-column count mistake |
| Correct season and division | `Div == E0`; valid date in the documented season range | Adds explicit season-domain check to date parsing |
| One distinct home and away club per match | Non-empty team names; home differs from away | Adds explicit role check |
| Complete double round-robin | Exactly 20 clubs, 380 ordered pairs, no duplicate; compare all possible ordered pairs | Strengthens team counts and fixture uniqueness |
| 19 home and 19 away matches per club | Count each role independently | Same intended rule as original QC |
| Goals and shots on target are non-negative integers | Parse and check all four count fields | Complements missingness checks on the seven core fields |
| Result matches scoreline | `FTR` equals H/D/A according to sign of goal difference | Repeats original shell consistency check as an executable rule |
| Same home/away pairing used in reported results | Recompute differences and compare with live CSV/JSON; require separate Wilcoxon statistics and CI labels | Extends original fixed-constant verification to actual output files |

Missingness and meanings of all other columns remain as defined in the dictionary above. This ontology is deliberately small; it does not assert that referee, bookmaker, or other contextual variables are externally accurate. It cannot detect a systematic real-world score error that is internally consistent. Goal differences are discrete, not inherently independent across fixtures.

**Recorded original SHA-256:** `3e3a8352f9ada6789c508d6ca184424421fed56a30400904a4a327c583407e62` (OpenCode baseline and human-verification evidence collection, 6 December 2026; see [verification summary](../evidence/verification_summary.md)).
