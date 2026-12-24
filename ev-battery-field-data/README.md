# EV battery field data

If a lab wanted to age a battery the way real drivers do, what should its test look like?

This project loads 5,100 real drives by 8 electric cars into a SQLite database and answers that with 5 SQL queries, 2 charts and a [one-page brief](brief.pdf).

**Short answer:** about a third of the test should run below 10 °C. The three cars recorded in every season drove 35% of their kilometers there. The test should also use uneven discharges with many short ones, not full, steady cycles.

![Share of driving in each temperature band](charts/temperature_share.png)
![Tesla battery capacity against odometer](charts/capacity_vs_odometer.png)

## Results

| Question | Query | Answer |
|---|---|---|
| Who drove what? | [1](queries/1_who_drove_what.sql) | Tesla Model 3: 2,709 drives, 59,579 km. Two VW ID.3s: 1,347 drives, 33,537 km. Five CUPRA Borns: 1,042 drives, 10,125 km. |
| How cold is real driving? | [2](queries/2_how_cold.sql) | Below 10 °C: 34% of the Tesla's km and 36% of the ID.3s'. The CUPRAs show 82%, but were only recorded from November to April. |
| How short are real trips? | [3](queries/3_how_short.sql) | Under 5 km: 37% of Tesla drives, 36% for the ID.3s, 49% for the CUPRAs, counting drives of 0.5 km or more. |
| How fast did the Tesla's battery fade? | [4](queries/4_tesla_fade.sql) | Capacity fell 5.5% over 60,697 km (medians of the first and last 10 of 259 readings). |
| How full are batteries at the start of a trip? | [5](queries/5_how_full.sql) | 65% on average. 21% of trips start above 80%, ranging from 10% to 47% by car. |

## Run it

You need Python 3.11 or newer. Run these from this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python download.py       # gets the 3 raw files and checks them
python build.py          # builds battery.db and runs the odometer check
python run_queries.py    # prints all 5 answers
python charts.py         # redraws both charts
python -m pytest         # 4 tests
```

`build.py` can run twice without changing anything. To rebuild the brief, open `brief.html` in Chrome and print it to PDF. Its numbers are typed in by hand, so update them if the data changes.

## How it works

`download.py` → `raw/` → three loaders called by `build.py` → `battery.db` → `queries/` and `charts.py`

The tables are in [schema.sql](schema.sql): `cars`, `drives` and `capacity` are linked by `car_id`, and `rejected_rows` logs anything left out.

## Data problems and what was done

- **Mixed units.** 1,005 of 2,711 Tesla distances are in meters, not kilometers. They are converted using the unit in each value. Ignoring the unit would give 266,477 km. The fixed total is 98.2% of the car's own odometer change, and `build.py` fails if that check drifts.
- **Tiny moves.** The Tesla file logs moves as short as 10 m, while the other file has nothing under 0.5 km. Counting every row, 57% of Tesla drives are under 5 km. On the same footing as the other cars, it is 37%. Query 3 shows both.
- **Impossible speeds.** Drives averaging over 150 km/h are rejected. That removes 2 Tesla rows, both under 100 m long.
- **Missing values stay blank.** 1,097 Tesla drives have no energy use, 82 trips have no temperature and 17 have no charge level.
- **Odd capacity readings are kept.** Some drop by 2 kWh and recover, down to 47.0 kWh. This is why the fade uses medians.

## Limits

- One Tesla can't stand for all Teslas. It aged and gained mileage together, so the cause of the fade can't be separated.
- The first capacity reading was at 22,535 km, so the loss since new is unknown.
- Temperatures are not battery cell temperatures. The Tesla file only says "Temp"; its exact meaning was not confirmed.
- There is no charging speed, charging temperature or parking time.

## Credits

The raw data isn't stored here. `download.py` gets small copies from [sumit-kolpe/ev-battery-forecasting](https://github.com/sumit-kolpe/ev-battery-forecasting/tree/main/data). None of that project's code is used.

- **Tesla files:** Urban et al., 2026, [Electric Vehicle Usage and State of Health Data](https://doi.org/10.14459/2026mp1845276), CC BY-SA 4.0
- **Trips file:** Schreiber et al., 2026, [TUM Electric Vehicle UDS Dataset](https://zenodo.org/records/17532823), CC BY-NC 4.0, non-commercial use only
- **Aging mechanisms:** [Lithium ion battery degradation: what you need to know](https://pubs.rsc.org/en/content/articlehtml/2021/cp/d1cp00359c), 2021

The code, queries, charts and brief were written by Claude (AI), following a project roadmap.
