-- Вартість INSERT: вставка 200 000 рядків у порожні копії таблиці без вторинного індексу і з ним.
\timing on
SELECT setseed(0.7);
DROP TABLE IF EXISTS loans_no_idx, loans_with_idx;
CREATE TABLE loans_no_idx   (LIKE loans INCLUDING DEFAULTS);
CREATE TABLE loans_with_idx (LIKE loans INCLUDING DEFAULTS);
CREATE INDEX ON loans_with_idx (status, created_at) INCLUDE (reader_card);

\echo '--- INSERT 200k rows: table WITHOUT secondary index'
INSERT INTO loans_no_idx (id, reader_card, book_id, fine, status, created_at)
SELECT g, 'R' || lpad(((random()*300000)::int)::text, 6, '0'), (random()*200000)::int, 0,
       (ARRAY['issued','returned','overdue','lost'])[floor(random()*4+1)],
       TIMESTAMPTZ '2026-10-18 12:00:00+00' - (random() * interval '730 days')
FROM generate_series(1, 200000) g;

\echo '--- INSERT 200k rows: table WITH covering index (status, created_at) INCLUDE (reader_card)'
INSERT INTO loans_with_idx SELECT * FROM loans_no_idx;

\echo '--- for comparison: same copy into the table without index'
TRUNCATE loans_no_idx;
INSERT INTO loans_no_idx SELECT * FROM loans_with_idx;

DROP TABLE loans_no_idx, loans_with_idx;
