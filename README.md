# Лабораторна робота №5

Варіант 4: таблиця `loans` бібліотечної системи, звіт топ-20 читачів за кількістю повернутих видач за поточний рік.

Роботу виконано на PostgreSQL 17.3. Кожен `EXPLAIN (ANALYZE, BUFFERS)` виконано один раз.

| Файл | Що робить | Вивід |
|---|---|---|
| [`sql/01_seed_loans.sql`](sql/01_seed_loans.sql) | створення та наповнення таблиці | — |
| [`sql/02_table_stats.sql`](sql/02_table_stats.sql) | розмір таблиці, вибірковість умов | [`results/table_stats.txt`](results/table_stats.txt) |
| [`sql/03_report_query.sql`](sql/03_report_query.sql) | звіт під `EXPLAIN ANALYZE` | [`results/plan_before.txt`](results/plan_before.txt), [`results/plan_after.txt`](results/plan_after.txt) |
| [`sql/04_create_index.sql`](sql/04_create_index.sql) | створення індексу | [`results/create_index.txt`](results/create_index.txt) |
| [`sql/05_insert_cost.sql`](sql/05_insert_cost.sql) | вартість INSERT з індексом і без | [`results/insert_cost.txt`](results/insert_cost.txt) |

Запит звіту:

```
SELECT reader_card, COUNT(*) AS returned_loans
FROM loans
WHERE status = 'returned' AND created_at >= '2026-01-01'
GROUP BY reader_card
ORDER BY returned_loans DESC
LIMIT 20;
```

## Завдання 1. Діагностика через EXPLAIN ANALYZE

| Параметр | Значення |
|---|---|
| рядків (`reltuples`) | 4 999 847 |
| сторінок heap (`relpages`) | 45 427 × 8 КБ = 355 MB |
| `status = 'returned'` | 24.99% |
| `created_at >= 2026-01-01` | 1 992 235 рядків (39.8%) |
| обидві умови разом | 497 520 рядків (9.95%) |
| різних читачів | 300 001 |

План до змін:

```
 Limit  (cost=161414.85..161414.90 rows=20 width=16) (actual time=778.440..778.443 rows=20 loops=1)
   Buffers: shared hit=12843 read=32584, temp read=1036 written=2154
   ->  Sort  (cost=161414.85..162016.77 rows=240769 width=16) (actual time=778.437..778.439 rows=20 loops=1)
         Sort Key: (count(*)) DESC
         Sort Method: top-N heapsort  Memory: 26kB
         Buffers: shared hit=12843 read=32584, temp read=1036 written=2154
         ->  HashAggregate  (cost=148676.67..155008.07 rows=240769 width=16) (actual time=681.520..759.246 rows=242881 loops=1)
               Group Key: reader_card
               Planned Partitions: 4  Batches: 5  Memory Usage: 8241kB  Disk Usage: 11088kB
               Buffers: shared hit=12843 read=32584, temp read=1036 written=2154
               ->  Seq Scan on loans  (cost=0.00..120425.89 rows=502236 width=8) (actual time=0.155..534.418 rows=497520 loops=1)
                     Filter: ((created_at >= '2026-01-01 00:00:00+01'::timestamp with time zone) AND (status = 'returned'::text))
                     Rows Removed by Filter: 4502480
                     Buffers: shared hit=12843 read=32584
 Planning:
   Buffers: shared hit=50 read=1
 Planning Time: 6.367 ms
 Execution Time: 787.350 ms
```

- Вузол `Seq Scan on loans` один: на `status` і `created_at` індексу немає, 
тож сервер перевіряє `WHERE` для кожного рядка.
- Планова кількість рядків `rows=502 236`, фактична `actual rows=497 520`, тобто похибка невелика. 
- `Rows Removed by Filter: 4 502 480`: щоб знайти 10% рядків, сервер перевірив усі 5 млн.
- Скан займає `actual time` 534 мс, запит цілком — `Execution Time` 787 мс. Ще 225 мс займає `HashAggregate`

Чому повний скан такий довгий. PostgreSQL читає таблицю сторінками і без індексу Seq Scan мусить прочитати всі сторінки:
`shared hit=12 843 + read=32 584 = 45 427`. 32 584 сторінки (≈255 MB) не було в буферному кеші PostgreSQL, 
тож їх довелося запитувати в ОС або з диска. На кожній сторінці перевіряються обидві умови для 110 рядків. 
Це видно й в оцінці вартості: `45 427·seq_page_cost + 5 000 000·cpu_tuple_cost + 5 000 000·2·cpu_operator_cost = 45 427 + 50 000 + 25 000 = 120 427`,
що збігається з `cost=…120425.89`.

`cost` — умовні одиниці планувальника (1 = послідовне читання однієї сторінки). Час видно лише в `actual time` та `Execution Time`.

## Завдання 2. Проєктування індексу

```
CREATE INDEX loans_status_created_cover_idx ON loans (status, created_at) INCLUDE (reader_card);
VACUUM ANALYZE loans;
```

Побудова зайняла 7.6 с, розмір індексу 204 MB.

Чому B-Tree, а не Hash:
- `created_at >= '2026-01-01'` — діапазонна умова. Hash підтримує лише `=`, 
а B-Tree зберігає ключі відсортованими і знаходить діапазон одним спуском по дереву.
- Hash не буває композитним і не підтримує `INCLUDE`.
- `GROUP BY reader_card` і `ORDER BY COUNT(*)` індекс не прискорить, бо групування йде не за ключем індексу.

Чому порядок саме такий (status, created_at): у `WHERE` стоїть рівність `status = 'returned'` і діапазон `created_at >=`. 
Спочатку йде стовпець з рівністю, потім з діапазоном. Тоді всі потрібні записи лежать одним суцільним відрізком: 
усередині `status = 'returned'` вони відсортовані за датою. 
При порядку `(created_at, status)` довелося б пройти всі записи за 2026 рік (≈2 млн) і відфільтровувати `status`.

Чому `INCLUDE (reader_card)`: крім умов, запит читає лише `reader_card`. Тоді індекс покривний, 
і всі дані беруться з нього без звернення до таблиці (Index Only Scan).

Вплив на INSERT: вставка 200 000 рядків займає близько 250 мс без індексу і близько 935 мс з індексом, 
тобто приблизно у 3.7 раза повільніше. Кожен INSERT тепер оновлює ще й B-Tree.

Чи виправданий компроміс: так. 
Видачі вставляються по одній, коли читач бере книгу, тож зайві частки мілісекунди на вставку непомітні.

## Завдання 3. Повторний вимір

```
 Limit  (cost=60988.50..60988.55 rows=20 width=16) (actual time=304.798..304.801 rows=20 loops=1)
   Buffers: shared hit=200734 read=3000, temp read=1035 written=2148
   ->  Sort  (cost=60988.50..61593.34 rows=241935 width=16) (actual time=304.796..304.798 rows=20 loops=1)
         Sort Key: (count(*)) DESC
         Sort Method: top-N heapsort  Memory: 26kB
         Buffers: shared hit=200734 read=3000, temp read=1035 written=2148
         ->  HashAggregate  (cost=48251.89..54550.70 rows=241935 width=16) (actual time=210.944..285.641 rows=242881 loops=1)
               Group Key: reader_card
               Planned Partitions: 4  Batches: 5  Memory Usage: 8241kB  Disk Usage: 11080kB
               Buffers: shared hit=200734 read=3000, temp read=1035 written=2148
               ->  Index Only Scan using loans_status_created_cover_idx on loans  (cost=0.43..20319.83 rows=496570 width=8) (actual time=0.250..88.100 rows=497520 loops=1)
                     Index Cond: ((status = 'returned'::text) AND (created_at >= '2026-01-01 00:00:00+01'::timestamp with time zone))
                     Heap Fetches: 0
                     Buffers: shared hit=200734 read=3000
 Planning:
   Buffers: shared hit=28
 Planning Time: 3.745 ms
 Execution Time: 313.426 ms
```

З'явився вузол `Index Only Scan` з `Heap Fetches: 0`: усі стовпці запиту (`status`, `created_at`, `reader_card`) є в індексі, а visibility map заповнена після `VACUUM`, тож таблиця не читається зовсім.

**Чому не Index Scan чи Bitmap Heap Scan:** умова `status = 'returned'` разом із датою відбирає ≈10% рядків. При такій вибірковості Index Scan зробив би 497 520 випадкових звернень до таблиці, а Bitmap Heap Scan прочитав би всі 45 427 сторінок, бо потрібні рядки є на кожній.

| Конфігурація | Вузол скану | Execution Time | Прискорення |
|---|---|---|---|
| без індексу | Seq Scan | 787 мс | немає (база для порівняння) |
| `(status, created_at) INCLUDE (reader_card)` | Index Only Scan | 313 мс | у 2.5 раза швидше |

Чому лише 2.5: сам скан прискорився в 6 разів (534 -> 88 мс), але індекс не зачіпає агрегацію. 
`HashAggregate` групує 497 тис. рядків у 243 тис. читачів і, не вміщуючись у `work_mem = 4MB`, виливається на диск. 
Це тепер займає десь дві третини часу.

## Завдання 4. Рівні ізоляції

Бібліотекар читає видачу (`SELECT fine, status FROM loans WHERE id = $1`) і за кілька секунд читає її повторно перед `UPDATE`. 
Між цими читаннями інший процес виконує `UPDATE loans SET status = 'returned' WHERE id = $1; COMMIT;`.

1. Аномалія на Read Committed — non-repeatable read. 
У Read Committed кожен оператор бачить дані на момент свого початку, тому другий `SELECT` бачить зафіксовану чужу зміну. 
Бібліотекар отримає різні значення `status`. Це не dirty read, бо зміна вже закомічена. 
Це й не phantom read, бо змінився не набір рядків, а значення в уже прочитаному рядку.

2. Потрібен `REPEATABLE READ`:

```
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT fine, status FROM loans WHERE id = $1;   -- знімок фіксується тут
SELECT fine, status FROM loans WHERE id = $1;   -- те саме, що й уперше
UPDATE loans SET fine = fine - 5 WHERE id = $1; -- якщо рядок змінено після знімка -> ERROR 40001
COMMIT;
```

Уся транзакція бачить один знімок, взятий на першому операторі, тому повторні читання повертають ті самі значення. 
Якщо транзакція змінює рядок, який інша транзакція вже змінила після знімка, Postgres перериває її з помилкою `40001 could not serialize access`.

3. Побічний ефект `SERIALIZABLE`: він додатково відстежує залежності між транзакціями і запобігає ще й write skew. 
Через це помилка `40001` виникає частіше, навіть коли транзакції пишуть різні рядки. 
Код застосунку мусить обгортати кожну транзакцію в цикл повторів (retry).

## AI Usage

| Інструмент ШІ | Список промптів або опис задачі, делегованої ШІ |
|---|---|
| Claude Code | 1. Реалізація завдань 1–4<br>2. Делеговано ШІ задачу по оформленню звіту за прикладом попереднього завдання. |
