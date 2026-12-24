CREATE TABLE IF NOT EXISTS cars (
  car_id TEXT PRIMARY KEY,
  model TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS drives (
  drive_id TEXT PRIMARY KEY,
  car_id TEXT NOT NULL REFERENCES cars(car_id),
  start_time TEXT NOT NULL,
  km REAL NOT NULL,
  temp_c REAL,
  speed_kmh REAL,
  wh_per_km REAL,
  soc_start REAL
);
CREATE TABLE IF NOT EXISTS capacity (
  car_id TEXT NOT NULL REFERENCES cars(car_id),
  read_date TEXT NOT NULL,
  odometer_km INTEGER NOT NULL,
  kwh REAL NOT NULL,
  PRIMARY KEY (car_id, read_date)
);
CREATE TABLE IF NOT EXISTS rejected_rows (
  source TEXT,
  source_row INTEGER,
  reason TEXT,
  PRIMARY KEY (source, source_row, reason)
);
