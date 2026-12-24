-- Share of each car's kilometers in each temperature band (outside air for the VW/CUPRA cars).
-- Drives with no temperature are left out, and km_with_temp shows what remains.
SELECT
  c.model,
  c.car_id,
  ROUND(SUM(d.km)) AS km_with_temp,
  ROUND(100.0 * SUM(CASE WHEN d.temp_c < 0 THEN d.km ELSE 0 END) / SUM(d.km), 1) AS below_0,
  ROUND(100.0 * SUM(CASE WHEN d.temp_c >= 0 AND d.temp_c < 10 THEN d.km ELSE 0 END) / SUM(d.km), 1) AS from_0_to_10,
  ROUND(100.0 * SUM(CASE WHEN d.temp_c >= 10 AND d.temp_c < 20 THEN d.km ELSE 0 END) / SUM(d.km), 1) AS from_10_to_20,
  ROUND(100.0 * SUM(CASE WHEN d.temp_c >= 20 AND d.temp_c < 30 THEN d.km ELSE 0 END) / SUM(d.km), 1) AS from_20_to_30,
  ROUND(100.0 * SUM(CASE WHEN d.temp_c >= 30 THEN d.km ELSE 0 END) / SUM(d.km), 1) AS above_30
FROM drives d
JOIN cars c ON c.car_id = d.car_id
WHERE d.temp_c IS NOT NULL
GROUP BY c.model, c.car_id
ORDER BY c.model, c.car_id;
