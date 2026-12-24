-- Share of drives under 5 km for each car.
-- The VW/CUPRA file has no trips under 0.5 km, but the Tesla file logs moves of a few meters.
-- pct_under_5km is only fair across cars when those are left out, so both versions are shown.
SELECT
  c.model,
  c.car_id,
  COUNT(*) AS all_drives,
  ROUND(100.0 * SUM(d.km < 5) / COUNT(*), 1) AS pct_under_5km_all,
  SUM(d.km >= 0.5) AS drives_from_half_km,
  ROUND(100.0 * SUM(d.km >= 0.5 AND d.km < 5) / SUM(d.km >= 0.5), 1) AS pct_under_5km
FROM drives d
JOIN cars c ON c.car_id = d.car_id
GROUP BY c.model, c.car_id
ORDER BY c.model, c.car_id;
