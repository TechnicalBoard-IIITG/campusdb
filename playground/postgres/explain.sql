-- Exercise E15: measure a query before and after you add an index.
--
-- 1. uv run python scripts/seed.py --large      (fills projects_large)
-- 2. Run this file and read the plan:
--    docker compose exec postgres psql -U campus_app -d campusdb -f /playground/postgres/explain.sql
-- 3. Finish sql/migrations/015_indexes.sql, then: uv run python scripts/setup.py
-- 4. Run this file again and compare.
--
-- Look for "Seq Scan" (reads every row) or "Index Scan" / "Bitmap Index Scan" (uses the index),
-- and compare the "Execution Time" lines. Run each query twice: the first run may read from disk.

\echo 'Indexes on projects_large:'
SELECT indexname, indexdef FROM pg_indexes WHERE tablename = 'projects_large';

\echo 'A selective query: the projects of one owner (about 10 of 200,000 rows)'
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, name, status
FROM projects_large
WHERE owner_id = 4242;

\echo 'A query that returns many rows: an index does not help much here. Why?'
EXPLAIN (ANALYZE)
SELECT COUNT(*)
FROM projects_large
WHERE owner_id > 1000;
