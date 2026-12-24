"""Download the three raw files into raw/ and check they are the expected versions."""
import hashlib
import urllib.request
from pathlib import Path

# Pinned to one commit so the numbers in the README stay reproducible.
COMMIT = "dc123015c551707aab5989e475b9357bcb335cbb"
BASE = f"https://raw.githubusercontent.com/sumit-kolpe/ev-battery-forecasting/{COMMIT}/data"
FILES = {
    "tesla_drives.csv": "fd65114ea59d561a72aa07dc743aa29f7c1acfee445a9746a26260fffc1dcfa0",
    "tesla_battery_capacity.csv": "f550187df611d6aec47a7d0cac89b4db404f4e74c39e23ff8dd4d2ddfb8926df",
    "trips.parquet": "6d8558b3abbc6258eeb89ed7a97438ac7245de2e8d44bdbe38734510a552e18e",
}

if __name__ == "__main__":
    Path("raw").mkdir(exist_ok=True)
    for name, expected in FILES.items():
        data = urllib.request.urlopen(f"{BASE}/{name}").read()
        if hashlib.sha256(data).hexdigest() != expected:
            raise SystemExit(f"{name} is not the version this project was built on")
        Path("raw", name).write_bytes(data)
        print(f"raw/{name}: {len(data):,} bytes, checksum ok")
