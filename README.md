# Лабораторна робота №10

Варіант 4: Авіакомпанія AirFly.

## Завдання 1. Карта відмовостійкості

![Resilience map](docs/resilience_map.png)

У системі 5 сервісів. BookingService — оркестратор, він викликає інші чотири:
PaymentService, SeatInventoryService, CheckInService і NotificationService.
Для кожного сервісу, який він викликає синхронно, у BookingService є окремий пул потоків.

| Виклик | Timeout | Retry | Circuit Breaker | Bulkhead |
|---|---|---|---|---|
| PaymentService | 2500 мс: 99% відповідей до 1200 мс (чекає банк), запас ×2 | 2 спроби, лише з `Idempotency-Key = booking_id` | 5 помилок -> 30 с | 20 потоків |
| SeatInventoryService | 300 мс: 99% відповідей до 80 мс, запас ×4 | 3 спроби, резерв прив'язаний до `booking_id` | 10 помилок -> 10 с | 15 потоків |
| CheckInService | 500 мс: 99% відповідей до 150 мс, запас ×3 | 3 спроби | 5 помилок -> 20 с | 5 потоків |
| NotificationService | 200 мс на відправку в Kafka | повторює Kafka-продюсер | не потрібен | не потрібен |

Коли retry небезпечний або безглуздий:
* Оплата без ключа ідемпотентності. Якщо перший запит пройшов, а відповідь загубилась, повтор спише гроші вдруге.
* Бізнес-відмови: «картку відхилено», «місць немає». Повтор дасть ту саму відповідь і лише навантажить сервіс.
* Коли Circuit Breaker розімкнений: сервіс і так вважається недоступним, повтори нічого не дадуть.

Чому Circuit Breaker для PaymentService і SeatInventoryService окремі. Це різні сервіси, і ламаються вони незалежно.
Якщо банк не працює 10 хвилин, спільний запобіжник розімкнувся б від помилок оплати і почав відхиляти ще й запити до місць,
хоча SeatInventoryService працює нормально. Тобто через одну зламану залежність ми вимкнули б і здорову.

Чому такий розподіл пулів. Найризиковіша залежність — PaymentService: він чекає зовнішній банк і відповідає найдовше,
тому його потоки зайняті найдовше, і йому потрібен найбільший пул. SeatInventoryService швидкий, але викликається
на кожному бронюванні, тому 15. CheckInService викликається рідко, тому 5.
Головне, що пули окремі: навіть якщо всі 20 потоків оплати зависнуть, бронювання місць і реєстрація далі працюють.

## Завдання 2. Retry з exponential backoff і full jitter

[`resilience/retry.py`](resilience/retry.py):

```
def retry(fn, max_attempts=5, base_delay=0.1, max_delay=2.0):
    for attempt in range(max_attempts):
        try:
            return fn()
        except TransientError as e:                    # лише тимчасові помилки;
            if attempt == max_attempts - 1:
                raise
            backoff = min(base_delay * 2 ** attempt, max_delay) 
            delay = random.uniform(0, backoff)                    # full jitter
            print(...)
            time.sleep(delay)
```

Фактичний вивід `python demo_retry.py`: сервіс падає 4 рази і відновлюється на 5-й спробі.

```
--- run 1: service fails first 4 calls ---
  attempt 1 failed: SeatInventoryService 503; sleeping   59.0 ms (backoff  100.0 ms)
  attempt 2 failed: SeatInventoryService 503; sleeping   23.2 ms (backoff  200.0 ms)
  attempt 3 failed: SeatInventoryService 503; sleeping  199.7 ms (backoff  400.0 ms)
  attempt 4 failed: SeatInventoryService 503; sleeping  702.4 ms (backoff  800.0 ms)
  -> seat 14A reserved
--- run 2: service fails first 4 calls ---
  attempt 1 failed: SeatInventoryService 503; sleeping   15.0 ms (backoff  100.0 ms)
  attempt 2 failed: SeatInventoryService 503; sleeping   35.8 ms (backoff  200.0 ms)
  attempt 3 failed: SeatInventoryService 503; sleeping  270.2 ms (backoff  400.0 ms)
  attempt 4 failed: SeatInventoryService 503; sleeping  338.3 ms (backoff  800.0 ms)
  -> seat 14A reserved
```

Full jitter потрібен, щоб тисячі клієнтів, які впали одночасно, не повторювали синхронно. 

## Завдання 3. Circuit Breaker

[`resilience/circuit_breaker.py`](resilience/circuit_breaker.py) реалізує явну стейт-машину:

| Перехід | Умова |
|---|---|
| Closed -> Open | спрацьовує після failure_threshold послідовних невдач (значення — параметр конструктора) |
| Open | усі виклики миттєво провалюються з власним типом винятку (CircuitOpenError чи аналог), БЕЗ жодної спроби реально викликати залежність, поки не сплив recovery_timeout |
| Open -> Half-Open | автоматично, коли з моменту розмикання минуло recovery_timeout секунд, і саме тоді, а не раніше, дозволяється РІВНО один пробний виклик |
| Half-Open -> Closed / Open | Half-Open -> Closed при успіху пробного виклику, Half-Open -> Open при невдачі — з поверненням до накопичення failure_count з нуля |

Тест `test_all_four_transitions` (з `recovery_timeout = 0.05 с`) проганяє всі переходи:
* 3 невдачі → OPEN;
* виклик у стані OPEN дає `CircuitOpenError`, і **лічильник викликів мок-залежності не змінився**;
* після `recovery_timeout` → HALF_OPEN, невдала проба → знову OPEN;
* після ще одного `recovery_timeout` успішна проба → CLOSED, `failure_count = 0`.

## Завдання 4. Bulkhead та Idempotency

Bulkhead ([`resilience/bulkhead.py`](resilience/bulkhead.py)): два окремі пули — `payment_pool` і `inventory_pool`. 
Тест `test_hung_payment_pool_does_not_block_inventory`: обидва потоки payment-пулу штучно «зависають», 
а одночасно запит через `inventory_pool` виконується одразу.

Idempotency ([`resilience/idempotency.py`](resilience/idempotency.py)): `POST /payment` зберігає відповідь для кожного `Idempotency-Key`. 
Повтор із тим самим ключем повертає збережену відповідь без звернення до банку. 
Тест `test_same_key_charges_exactly_once`: два виклики з одним ключем дають рівно одне списання (лічильник шлюзу = 1).

```
> python -m unittest -v
test_hung_payment_pool_does_not_block_inventory ... ok
test_all_four_transitions ... ok
test_same_key_charges_exactly_once ... ok
Ran 3 tests
OK
```

## Завдання 5. Health checks та graceful shutdown

[`resilience/health.py`](resilience/health.py):

| Ендпоінт | Що перевіряє | Чому |
|---|---|---|
| `/health/live` | лише те, що процес живий, без залежностей | Якщо live повертає помилку, цю копію сервісу треба перезапустити. Якби тут перевірялась БД, то при падінні БД перезапустились би всі копії CheckInService, і так по колу. Але БД від перезапуску сервісу не запрацює |
| `/health/ready` | БД, SeatInventoryService і те, що сервіс не вимикається | Якщо ready повертає помилку, копію сервісу не перезапускають, на неї лише тимчасово не шлють запити. Коли БД знову запрацює, запити підуть на неї знову |

Graceful shutdown у 4 кроки:
1. Отримання SIGTERM: сервіс отримує сигнал, що його треба вимкнути.
2. Дерегістрація з readiness: `/health/ready` повертає 503, і нові запити на цю копію сервісу більше не йдуть.
3. Очікування завершення in-flight запитів: чекаємо, поки доробляться запити, які вже в роботі.
4. Закриття ресурсів: закриваємо з'єднання з БД і SeatInventoryService.

Якщо переплутати кроки 2 і 3, копія сервісу чекає завершення запитів, але досі отримує нові. Запити не закінчуються, і зрештою процес убивають посеред обробки. Пасажири отримують обірвані з'єднання, а частина операцій лишається недоробленою (наприклад, місце призначено, а талон не видано).

## Завдання 6. Saga «пасажир бронює рейс» (orchestration)

### 6.1. Щасливий випадок

![Saga: щасливий випадок](docs/saga_happy.png)

| № | Хто | Локальна ACID-транзакція (COMMIT) | Команда / подія далі |
|---|---|---|---|
| 1 | BookingService | `INSERT booking (status = PENDING)` + `saga_log(STARTED)` у bookings DB | відповідь клієнту `201 PENDING`; команда `CapturePayment(booking_id, amount)` з `Idempotency-Key = booking_id` → PaymentService |
| 2 | PaymentService | списання в банку + `INSERT payment (CAPTURED)` у payments DB | подія `PaymentCaptured(payment_id)` → BookingService |
| 3 | BookingService | `status = PAYMENT_CAPTURED` | команда `ReserveSeat(booking_id, flight, class)` → SeatInventoryService |
| 4 | SeatInventoryService | місце `14A` → SOLD (умовний `UPDATE … WHERE status='FREE'`) у seats DB | подія `SeatReserved(14A)` → BookingService |
| 5 | BookingService | `status = CONFIRMED`, генерується PNR | подія `BookingConfirmed` → NotificationService → email/push пасажиру |

Кожен сервіс фіксує лише свою БД. Розподіленої транзакції (2PC) немає, а цілісність забезпечують послідовність кроків і компенсації. Оркестратор записує кожен крок у `saga_log`, тож після падіння він продовжує сагу з останнього зафіксованого кроку.

### 6.2. Відмова: місце зайняли після успішного списання

![Saga: відмова і компенсація](docs/saga_fail.png)

Кроки 1–3 пройшли: гроші вже списано і зафіксовано в payments DB. На кроці 4 SeatInventoryService виявляє, що останнє місце класу ECONOMY щойно продано іншому пасажиру.

| № | Хто | Локальна ACID-транзакція (COMMIT) | Команда / подія далі |
|---|---|---|---|
| 4а | SeatInventoryService | вільних місць 0, у seats DB нічого не змінюється | подія `SeatUnavailable` -> BookingService |
| 5а | BookingService | `status = COMPENSATING`. За `saga_log` видно, що компенсувати треба лише крок 2 (оплату) | компенсуюча команда `RefundPayment(payment_id, amount)` з `Idempotency-Key = refund:booking_id` -> PaymentService |
| 6 | PaymentService | повернення коштів у банку + новий запис `REFUND` у payments DB. Запис `CAPTURE` не видаляється | подія `PaymentRefunded(refund_id)` -> BookingService |
| 7 | BookingService | `status = REJECTED_SEAT_UNAVAILABLE` (фінальний стан) | подія `BookingRejected(reason, refund_id)` -> NotificationService -> email/push пасажиру |

Клієнт дізнається:
* одразу після кроку 1 він бачить `PENDING` («обробляємо оплату»);
* після 7 він отримує email/push «На жаль, місце в обраному класі щойно зайняли. Кошти 18 950 грн повернуто, вони надійдуть протягом 3–5 банківських днів»;
* `GET /bookings/{id}` повертає `REJECTED_SEAT_UNAVAILABLE` з `refund_id`.

> Чому Refund, а не «rollback». Транзакція оплати вже зафіксована в іншому сервісі й у банку. Її неможливо «відкотити», бо іншого ROLLBACK, крім нової операції, не існує. Компенсація — це окрема семантична дія, яка змінює стан світу в зворотний бік і сама має бути ідемпотентною та надійно доставленою.

### 6.3. Чому orchestration, а не choreography

Цей сценарій підходить під orchestration.
У процесі 5 кроків і ще 4 у компенсації, а orchestration радять від 4 кроків.
Потрібно бачити статус бронювання, і BookingService бере його з однієї таблиці `saga_log`.
Сервісами володіють різні команди, тому логіку «немає місця, поверни гроші» краще тримати в одному місці.
У choreography важко побачити, де процес застряг, як в інциденті 3.

## AI Usage

| Інструмент ШІ | Список промптів або опис задачі, делегованої ШІ |
|---|---|
| Claude Code | 1. Реалізація завдань 1–6<br>2. Створення діаграми за допомогою PlantUML.<br>3. Делеговано ШІ задачу по оформленню звіту за прикладом попереднього завдання. |
