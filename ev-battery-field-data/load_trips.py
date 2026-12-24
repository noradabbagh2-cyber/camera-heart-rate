"""Load the trips of the 2 VW ID.3s and 5 CUPRA Borns."""
import pandas as pd

from rules import log_rejection, reject_reason


def blank_if_missing(value):
    return None if pd.isna(value) else float(value)


def load_trips(conn, path="raw/trips.parquet"):
    df = pd.read_parquet(path)
    cars = df[["vehicle_id", "car_model"]].drop_duplicates()
    conn.executemany(
        "INSERT OR IGNORE INTO cars VALUES (?, ?)",
        cars.itertuples(index=False, name=None),
    )
    for i, trip in enumerate(df.itertuples(index=False)):
        # Whole-trip average, stops included. The file's own speed column skips stops.
        speed_kmh = trip.distance_km / (trip.duration_min / 60)
        reason = reject_reason(trip.distance_km, speed_kmh)
        if reason:
            log_rejection(conn, "trips.parquet", i, reason)
            continue
        # wh_per_km stays blank: this file has battery percent per 100 km, not energy.
        conn.execute(
            "INSERT OR IGNORE INTO drives VALUES (?, ?, ?, ?, ?, ?, NULL, ?)",
            (
                trip.trip_id,
                trip.vehicle_id,
                str(trip.start_ts),
                trip.distance_km,
                blank_if_missing(trip.ambient_temp_mean),
                speed_kmh,
                blank_if_missing(trip.soc_start),
            ),
        )
    conn.commit()
