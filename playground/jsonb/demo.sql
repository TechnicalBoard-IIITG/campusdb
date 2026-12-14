-- JSONB playground (needs exercise E12). Every query here only reads data.

\echo '1. Metadata of three projects'
SELECT name, metadata
FROM projects
WHERE metadata <> '{}'::jsonb
ORDER BY name
LIMIT 3;

\echo '2. One field as text with ->>'
SELECT name, metadata ->> 'github' AS github
FROM projects
WHERE metadata ? 'github'
ORDER BY name
LIMIT 5;

\echo '3. Projects that use Python (? tests an array element)'
SELECT name, category
FROM projects
WHERE metadata -> 'technologies' ? 'Python'
ORDER BY name;

\echo '4. Team projects (@> tests containment; a GIN index can speed this up)'
SELECT COUNT(*) AS team_projects
FROM projects
WHERE metadata @> '{"tags": ["team"]}';

\echo '5. Technologies, most used first (one row per array element)'
SELECT technology, COUNT(*) AS projects
FROM projects, jsonb_array_elements_text(metadata -> 'technologies') AS technology
GROUP BY technology
ORDER BY projects DESC, technology
LIMIT 10;
