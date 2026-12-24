-- Tesla battery capacity by month, beside kilometers, temperature and energy use.
-- Each table is grouped by month BEFORE the join. Joining first would repeat rows and inflate km.
WITH monthly_capacity AS (
  SELECT
    strftime('%Y-%m', read_date) AS month,
    COUNT(*) AS readings,
    AVG(kwh) AS avg_kwh
  FROM capacity
  WHERE car_id = 'TESLA1'
  GROUP BY month
),
monthly_drives AS (
  SELECT
    strftime('%Y-%m', start_time) AS month,
    SUM(km) AS km,
    AVG(temp_c) AS avg_temp_c,
    -- Weighted by distance, using only drives that have an energy value.
    SUM(km * wh_per_km) / SUM(CASE WHEN wh_per_km IS NOT NULL THEN km END) AS wh_per_km
  FROM drives
  WHERE car_id = 'TESLA1'
  GROUP BY month
)
SELECT
  c.month,
  c.readings,
  ROUND(c.avg_kwh, 2) AS avg_kwh,
  ROUND(d.km) AS km,
  ROUND(d.avg_temp_c, 1) AS avg_temp_c,
  ROUND(d.wh_per_km) AS wh_per_km
FROM monthly_capacity c
LEFT JOIN monthly_drives d ON d.month = c.month
ORDER BY c.month;
