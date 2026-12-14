-- PostgreSQL playground. Every query here only reads data.
-- Run: docker compose exec postgres psql -U campus_app -d campusdb -f /playground/postgres/demo.sql

\echo '1. The five newest projects'
SELECT id, name, category, status, created_at::date AS created
FROM projects
ORDER BY created_at DESC
LIMIT 5;

\echo '2. Projects per status'
SELECT status, COUNT(*) AS total
FROM projects
GROUP BY status
ORDER BY total DESC;

\echo '3. Students with their number of projects (LEFT JOIN keeps students with none)'
SELECT s.full_name, COUNT(p.id) AS projects
FROM students s
LEFT JOIN projects p ON p.owner_id = s.id
GROUP BY s.id
ORDER BY projects DESC, s.full_name
LIMIT 10;

\echo '4. Students who own more than three projects (HAVING filters groups)'
SELECT s.full_name, COUNT(*) AS projects
FROM students s
JOIN projects p ON p.owner_id = s.id
GROUP BY s.id
HAVING COUNT(*) > 3
ORDER BY projects DESC;

\echo '5. Completion rate per category'
SELECT category,
       COUNT(*) AS total,
       ROUND(100 * AVG((status = 'Completed')::int), 1) AS completed_percent
FROM projects
GROUP BY category
ORDER BY completed_percent DESC;
