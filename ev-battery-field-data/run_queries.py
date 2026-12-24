"""Run every query in queries/ and print the results."""
import sqlite3
from pathlib import Path

import pandas as pd

if __name__ == "__main__":
    conn = sqlite3.connect("file:battery.db?mode=ro", uri=True)
    for path in sorted(Path("queries").glob("*.sql")):
        print(f"\n== {path.stem} ==")
        print(pd.read_sql_query(path.read_text(), conn).to_string(index=False))
