-- Варіант 4: таблиця видач бібліотечної системи.
-- Адаптація seed_orders.sql: customer_email -> reader_card, total -> fine,
-- статуси видачі: issued / returned / overdue / lost. setseed робить генерацію детермінованою.
DROP TABLE IF EXISTS loans;

CREATE TABLE loans (
    id          BIGSERIAL PRIMARY KEY,
    reader_card TEXT NOT NULL,
    book_id     INT NOT NULL,
    fine        NUMERIC(8,2) NOT NULL DEFAULT 0,
    status      TEXT NOT NULL DEFAULT 'issued',
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

SELECT setseed(0.42);

INSERT INTO loans (reader_card, book_id, fine, status, created_at)
SELECT
    'R' || lpad(((random()*300000)::int)::text, 6, '0'),
    (random()*200000)::int,
    (random()*50)::numeric(8,2),
    (ARRAY['issued','returned','overdue','lost'])[floor(random()*4+1)],
    TIMESTAMPTZ '2026-10-18 12:00:00+00' - (random() * interval '730 days')
FROM generate_series(1, 5000000);

VACUUM ANALYZE loans;
