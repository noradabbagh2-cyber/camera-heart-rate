"""Load the Tesla drives, with every distance in kilometers."""
import pandas as pd

from load_capacity import number
from rules import log_rejection, reject_reason

KM_PER_UNIT = {"km": 1, "m": 0.001}


def to_km(text):
    """'45.2 km' -> 45.2 and '999 m' -> 0.999. An unknown unit is an error."""
    value, unit = text.split()
    return float(value) * KM_PER_UNIT[unit]


def load_tesla_drives(conn, path="raw/tesla_drives.csv"):
    df = pd.read_csv(path)
    conn.execute("INSERT OR IGNORE INTO cars VALUES ('TESLA1', 'Tesla Model 3')")
    for i, row in enumerate(df.itertuples(index=False)):
        start_ms, distance, temp, speed, consumption = row
        km = to_km(distance)
        speed_kmh = number(speed)
        reason = reject_reason(km, speed_kmh)
        if reason:
            log_rejection(conn, "tesla_drives.csv", i, reason)
            continue
        conn.execute(
            "INSERT OR IGNORE INTO drives VALUES (?, 'TESLA1', ?, ?, ?, ?, ?, NULL)",
            (
                f"T{i}",  # the file has no drive ID, so use the row number
                str(pd.to_datetime(start_ms, unit="ms")),
                km,
                number(temp),
                speed_kmh,
                None if pd.isna(consumption) else number(consumption),
            ),
        )
    conn.commit()
