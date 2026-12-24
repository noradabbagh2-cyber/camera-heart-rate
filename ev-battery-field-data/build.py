"""Build battery.db from raw/ and check it. Safe to run more than once."""
import sqlite3
from pathlib import Path

from load_capacity import load_capacity
from load_tesla_drives import load_tesla_drives
from load_trips import load_trips


def build(db="battery.db"):
    conn = sqlite3.connect(db)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(Path("schema.sql").read_text())
    load_capacity(conn)
    load_tesla_drives(conn)
    load_trips(conn)
    return conn


def odometer_check(conn):
    """Kilometers from the Tesla's drives, and from its own odometer."""
    driven = conn.execute("SELECT SUM(km) FROM drives WHERE car_id = 'TESLA1'").fetchone()[0]
    odometer = conn.execute(
        "SELECT MAX(odometer_km) - MIN(odometer_km) FROM capacity WHERE car_id = 'TESLA1'"
    ).fetchone()[0]
    return driven, odometer


if __name__ == "__main__":
    conn = build()
    for table in ("cars", "drives", "capacity", "rejected_rows"):
        print(f"{table}: {conn.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]:,} rows")
    for row in conn.execute("SELECT * FROM rejected_rows"):
        print("  rejected:", *row)
    driven, odometer = odometer_check(conn)
    print(f"Tesla drives {driven:,.0f} km, odometer {odometer:,} km: {driven / odometer:.1%}")
    if not 0.95 <= driven / odometer <= 1.02:
        raise SystemExit("Odometer check FAILED: look for a unit problem")
