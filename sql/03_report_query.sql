-- Щотижневий звіт: топ-20 читачів за кількістю успішно повернутих видач за поточний рік.
EXPLAIN (ANALYZE, BUFFERS)
SELECT reader_card, COUNT(*) AS returned_loans
FROM loans
WHERE status = 'returned' AND created_at >= '2026-01-01'
GROUP BY reader_card
ORDER BY returned_loans DESC
LIMIT 20;
