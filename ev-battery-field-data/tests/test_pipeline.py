"""Run with `python -m pytest` from the project folder, after download.py."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from build import build, odometer_check  # noqa: E402
from load_tesla_drives import to_km  # noqa: E402


@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    if not Path("raw/trips.parquet").exists():
        pytest.fail("raw files are missing: run `python download.py` first")
    return tmp_path / "test.db"


def one(conn, sql):
    return conn.execute(sql).fetchone()[0]


def test_units():
    assert to_km("45.2 km") == pytest.approx(45.2)
    assert to_km("999 m") == pytest.approx(0.999)
    with pytest.raises(KeyError):
        to_km("3 mi")


def test_missing_values_stay_blank(db):
    conn = build(db)
    # 1,097 are blank in the raw file; the 2 rejected drives were also blank.
    assert one(conn, "SELECT COUNT(*) FROM drives WHERE car_id = 'TESLA1' AND wh_per_km IS NULL") == 1095
    assert one(conn, "SELECT COUNT(*) FROM drives WHERE temp_c IS NULL") == 82
    assert one(conn, "SELECT COUNT(*) FROM drives WHERE car_id != 'TESLA1' AND soc_start IS NULL") == 17


def test_running_twice_adds_no_duplicates(db):
    tables = ("cars", "drives", "capacity", "rejected_rows")
    first = [build(db).execute(f"SELECT * FROM {t}").fetchall() for t in tables]
    second = [build(db).execute(f"SELECT * FROM {t}").fetchall() for t in tables]
    assert first == second
    cars, drives, capacity, rejected = map(len, first)
    assert (cars, capacity) == (8, 259)
    assert drives + rejected == 2711 + 2389  # every raw row is loaded or logged


def test_drives_match_odometer(db):
    driven, odometer = odometer_check(build(db))
    assert odometer == 60697
    assert driven == pytest.approx(59579, abs=1)
    assert 0.95 < driven / odometer < 1.02
