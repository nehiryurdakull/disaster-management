-- Query 1: Number of victims per disaster (JOIN, GROUP BY, COUNT)
SELECT d.name AS disaster, r.city, r.district, COUNT(v.victim_id) AS victim_count
FROM disasters d
JOIN regions r ON d.region_id = r.region_id
LEFT JOIN victims v ON v.disaster_id = d.disaster_id
GROUP BY d.name, r.city, r.district
ORDER BY victim_count DESC;

-- Query 2: Shelters that have people (HAVING and function)
SELECT s.name, s.capacity, s.current_occupancy,
       shelter_occupancy_rate(s.shelter_id) AS occupancy_percent
FROM shelters s
GROUP BY s.shelter_id, s.name, s.capacity, s.current_occupancy
HAVING s.current_occupancy > 0;

-- Query 3: Total distributed per resource category (JOIN, SUM)
SELECT r.category, SUM(d.quantity) AS total_distributed
FROM distributions d
JOIN resources r ON d.resource_id = r.resource_id
GROUP BY r.category
ORDER BY total_distributed DESC;

-- Query 4: Average assignment time per team in hours (AVG)
SELECT t.team_name,
       ROUND(AVG(EXTRACT(EPOCH FROM (a.end_time - a.start_time)) / 3600), 1) AS avg_hours
FROM team_assignments a
JOIN rescue_teams t ON a.team_id = t.team_id
WHERE a.end_time IS NOT NULL
GROUP BY t.team_name
ORDER BY avg_hours DESC;

-- Query 5: Top 3 regions by number of victims (ORDER BY, LIMIT)
SELECT r.city, r.district, COUNT(v.victim_id) AS victim_count
FROM victims v
JOIN disasters d ON v.disaster_id = d.disaster_id
JOIN regions r ON d.region_id = r.region_id
GROUP BY r.city, r.district
ORDER BY victim_count DESC
LIMIT 3;

-- Query 6: Resources below critical level (subquery)
SELECT name, category, stock_quantity, critical_level
FROM resources
WHERE resource_id IN (SELECT resource_id FROM resources
                      WHERE stock_quantity < critical_level);

-- Query 7: Teams with no active assignment (NOT EXISTS)
SELECT team_id, team_name, team_type
FROM rescue_teams t
WHERE NOT EXISTS (SELECT 1 FROM team_assignments a
                  WHERE a.team_id = t.team_id AND a.end_time IS NULL);
