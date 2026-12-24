"""Load the Tesla battery capacity readings."""
import pandas as pd


def number(text):
    """'52.2 kWh' -> 52.2"""
    return float(str(text).split()[0])


def load_capacity(conn, path="raw/tesla_battery_capacity.csv"):
    df = pd.read_csv(path)
    conn.execute("INSERT OR IGNORE INTO cars VALUES ('TESLA1', 'Tesla Model 3')")
    for row in df.itertuples(index=False):
        mileage, capacity, date = row
        conn.execute(
            "INSERT OR IGNORE INTO capacity VALUES ('TESLA1', ?, ?, ?)",
            (date, int(mileage), number(capacity)),
        )
    conn.commit()
