-- Drives and total kilometers for each car model.
SELECT
  c.model,
  COUNT(DISTINCT c.car_id) AS cars,
  COUNT(*) AS drives,
  ROUND(SUM(d.km)) AS total_km
FROM drives d
JOIN cars c ON c.car_id = d.car_id
GROUP BY c.model
ORDER BY total_km DESC;
