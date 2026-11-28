-- Фізичні параметри таблиці та вибірковість умов
SELECT relname, relpages, reltuples::bigint,
       pg_size_pretty(pg_relation_size('loans')) AS heap_size,
       current_setting('block_size') AS block_size,
       current_setting('seq_page_cost') AS seq_page_cost,
       current_setting('random_page_cost') AS random_page_cost,
       current_setting('cpu_tuple_cost') AS cpu_tuple_cost
FROM pg_class WHERE relname = 'loans';

SELECT status, count(*), round(100.0 * count(*) / sum(count(*)) OVER (), 2) AS pct
FROM loans GROUP BY status ORDER BY status;

SELECT count(*) FILTER (WHERE created_at >= '2026-01-01') AS this_year,
       count(*) FILTER (WHERE status = 'returned' AND created_at >= '2026-01-01') AS matching_rows,
       round(100.0 * count(*) FILTER (WHERE status = 'returned' AND created_at >= '2026-01-01') / count(*), 2) AS matching_pct,
       count(DISTINCT reader_card) AS readers
FROM loans;
