-- Charge level at the start of a trip, for the 7 cars that recorded it.
SELECT
  c.model,
  c.car_id,
  COUNT(*) AS trips_with_soc,
  ROUND(AVG(d.soc_start), 1) AS avg_soc_start,
  ROUND(100.0 * SUM(d.soc_start > 80) / COUNT(*), 1) AS pct_above_80
FROM drives d
JOIN cars c ON c.car_id = d.car_id
WHERE d.soc_start IS NOT NULL
GROUP BY c.model, c.car_id
ORDER BY c.model, c.car_id;
