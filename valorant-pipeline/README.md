# Is Valorant's 9-3 curse real?

**No.** Across 3,961 pro maps from 2024 to 2026, teams leading 9-3 at halftime lost 8.8% of the time (62 of 703), while teams leading 8-4 lost 18.4% (180 of 976).
The rule was set before looking at results: 9-3 is cursed only if it is lost more often than 8-4.

![Comeback rate by halftime score](comeback_rate.png)

| Halftime | Maps | Lost by the leader | Rate | 95% interval |
|---|---|---|---|---|
| 7-5 | 1,118 | 361 | 32.3% | 29.6% to 35.1% |
| 8-4 | 976 | 180 | 18.4% | 16.1% to 21.0% |
| **9-3** | **703** | **62** | **8.8%** | **6.9% to 11.1%** |
| 10-2 | 381 | 23 | 6.0% | 4.1% to 8.9% |
| 11-1 | 153 | 1 | 0.7% | 0.1% to 3.6% |
| 12-0 | 27 | 0 | 0.0% | 0.0% to 12.5% |

The 603 maps tied 6-6 are left out because nobody was leading. A 12-0 half is too rare to say much about.

## How to run it

You need Python 3.11 or newer. The raw files are not in this repo.

```bash
pip install -r requirements.txt
curl -L -o vct.zip https://www.kaggle.com/api/v1/datasets/download/ryanluong1/valorant-champion-tour-2021-2023-data
unzip -q vct.zip "vct_202[456]/*" -d raw
python pipeline.py
python analyze.py
python economy.py
pytest
```

You can also download the zip from the [Kaggle page](https://www.kaggle.com/datasets/ryanluong1/valorant-champion-tour-2021-2023-data) and unzip it so that you have `raw/vct_2024`, `raw/vct_2025` and `raw/vct_2026`.

| File | What it does |
|---|---|
| `pipeline.py` | Reads the raw files, checks them, builds `valorant.db` |
| `checks.py` | The quality rules |
| `schema.sql` | The tables |
| `halftime.sql`, `analyze.py` | The halftime question and the chart |
| `economy.sql`, `economy.py` | The force buy question |

## The tables

```mermaid
erDiagram
    matches ||--o{ maps : "is played on"
    teams ||--o{ maps : "plays"
    maps ||--o{ rounds : "has"
    teams ||--o{ rounds : "wins"
    rounds ||--o{ economy : "has"
    teams ||--o{ economy : "spends"
```

| Table | One row is | Columns |
|---|---|---|
| `teams` (78) | One team | `team_id` primary key, `team_name` |
| `matches` (1,554) | One series, such as a best of 3 | `match_id` primary key, `year`, `tournament`, `match_name` |
| `maps` (3,961) | One map in a series | `game_id` primary key, `match_id`, `map_name`, `team_a_id`, `team_b_id`, `score_a`, `score_b` |
| `rounds` (83,919) | One round on a map | `game_id` + `round_number` primary key, `winner_team_id`, `method` (how it was won) |
| `economy` (125,888) | One team's buy in one round | `game_id` + `round_number` + `team_id` primary key, `loadout_value` (whole team, in credits), `buy_type` |
| `rejected_rows` (970) | One bad row | `source_file`, `row_key`, `reason` |

## Quality checks

### Accuracy

- The final score is possible: 13 to 11 or less, or an overtime win by exactly 2.
- The rounds loaded for a map add up to its final score, for each team and not only in total.
- Team names fit the match name. This is how "Mega Minors" shows up: all 195 of its maps are NRG matches, so the pipeline renames it to NRG.
- As a separate one-time check, I compared halftime scores built from rounds with the dataset's own attack and defense scores. They agreed on all 3,963 maps that could be compared.

### Completeness

- Every map has two different teams, and no round numbers are missing.
- Every row read is either loaded or rejected, and the pipeline prints the sums to prove it. The rounds file lists each round twice, once per team, so only the winner's row is counted.

| Rows rejected | File | Reason |
|---|---|---|
| 877 | Game IDs | Map never played, series already won |
| 5 | Scores | No Game ID for this map (all five are showmatches) |
| 1 | Scores | Same map listed under two Game IDs, cannot tell which is which |
| 1 | Scores | Rounds do not add up to final score |
| 1 | Scores | No round data |
| 4 + 41 + 40 | Game IDs, rounds, economy | Belongs to a rejected map |

So of 3,969 maps with a score, 8 were rejected. The 877 are not errors: a best of 3 that ends 2-0 still lists its third map.

### Timeliness

The data was downloaded on December 24, 2026. Kaggle showed it as last updated on December 6, 2026. The newest year is 2026.

### Sustainability

- Running the pipeline twice gives an identical database. Each run rebuilds it in one transaction, so a crash leaves the old one in place.
- 18 tests cover the checks, the loader and both queries. GitHub Actions runs them on every push.
- `Dockerfile` runs the pipeline and the chart in a container.

## Extra question: force buy after losing pistol?

| Round after a lost pistol | Times | Won that round | Rounds won of the next 3 |
|---|---|---|---|
| Eco (save) | 5,172 | 10.2% | 1.11 |
| Force buy | 185 | 41.1% | 1.41 |

Teams that forced won more, but this doesn't prove that forcing is better. Forces are rare, and teams probably pick them when they already have more money, for example after planting the spike. "Force" here means a team loadout above 10,000 credits. Pistols where either team already had more than 9 rounds are left out, so three more rounds were always certain.

## Limits

- These are pro matches. Ranked games could be different.
- A bigger lead is naturally harder to lose, so this rule tests the strong version of the curse. It does not test whether 9-3 is lost more than it should be.
- Better teams get bigger leads. Team strength is not accounted for.
- The economy file has no data for the China league or Masters Shanghai 2024, so that question covers 3,029 of 3,961 maps.

## Credit

Data: [Valorant Champion Tour 2021-2026](https://www.kaggle.com/datasets/ryanluong1/valorant-champion-tour-2021-2023-data) by Ryan Luong, MIT license.

This project is not endorsed by Riot Games and does not reflect the views of Riot Games. Valorant is a trademark of Riot Games, Inc.

## What AI helped with

Claude Code wrote the first version of the code, tests and README from my project plan.
