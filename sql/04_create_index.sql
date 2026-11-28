-- Покривний композитний B-Tree: спершу стовпець рівності (status), потім діапазону (created_at),
-- INCLUDE (reader_card) дає Index Only Scan без звернень до таблиці.
\timing on
DROP INDEX IF EXISTS loans_status_created_cover_idx;
CREATE INDEX loans_status_created_cover_idx ON loans (status, created_at) INCLUDE (reader_card);
VACUUM ANALYZE loans;   -- оновлює visibility map, без якої Index Only Scan змушений ходити в таблицю
SELECT pg_size_pretty(pg_relation_size('loans_status_created_cover_idx')) AS index_size;
