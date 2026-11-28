# Лабораторна робота №3

## Завдання 1. Аналіз шарів та порушень

Вихідний код: [`legacy/flight_booking_service.py`](legacy/flight_booking_service.py).

```
class FlightBookingService:
    def __init__(self, db_connection):
        self.db = db_connection  # прямий psycopg2-конектор

    def place_booking(self, booking):
        cursor = self.db.cursor()
        cursor.execute(
            "INSERT INTO flight_bookings (id, passenger_id, total) VALUES (%s, %s, %s)",
            (booking.id, booking.passenger_id, booking.total)
        )
        self.db.commit()
        # ... виклики EmailObserver/SmsObserver з Лабораторної №2 ...
```

### Таблиця за шарами

| Шар | Фрагмент коду | Чому саме тут                                                                                                                                      |
|---|---|---|
| Frameworks & Drivers | створення `cursor`, `commit()` | Це API бібліотеки psycopg2 і самої Postgres.                                                                                                       |
| Interface Adapters | SQL-запит | Перекладає об'єкт `booking` на мову бази. Сюди ж належать самі `EmailObserver` / `SmsObserver`, що знають, як/яким методом надіслати повідомлення. |
| Use Cases/Application | виклик Observer'ів | Сценарії застосунку "Надіслати повідомлення про успішне оформлення замовлення"                                                                     |                                                                                                                                     |                                                                                                                                       |                                                                                                                                                  |
| Entities/Domain | перевірка `total` | Бізнес-правило «`total <= 0` неможливе».                                                                                                           |

### Яке правило порушено

У вихідному коді бізнес-метод `place_booking` сам створює курсор psycopg2, 
пише SQL і викликає `commit()`, тобто залежить від інших шарів.

Чому psycopg2 не повинен бути видимим із файлу бізнес-логіки:
1. Щоб перевірити правило «total > 0», доведеться піднімати Postgres.
2. Перехід на іншу БД змушує редагувати бізнес-логіку, хоча правила не змінились.
3. SQL змінюється через базу, а бізнес-правило — через бізнес, але вони живуть в одному методі.

Щоб це виправити необхідно, щоб внутрішній шар сам оголошував потрібний йому інтерфейс,
а зовнішній шар реалізував його.

---

## Завдання 2. Чистий Domain-шар

Файл: [`domain/booking.py`](domain/booking.py).

Клас `FlightBooking` містить лише дані бронювання та бізнес-правило `is_valid`.
Нагорі файлу задекларовано гарантію, що модуль не має зовнішніх залежностей.
Єдиний імпорт — `dataclasses` зі стандартної бібліотеки.

```
"""
DOMAIN LAYER — бронювання рейсу.

Жодних зовнішніх залежностей, за жодних обставин
"""
from dataclasses import dataclass


@dataclass
class FlightBooking:
    id: str
    passenger_id: str
    total: float

    @property
    def is_valid(self) -> bool:
        return self.total > 0
```

## Завдання 3. Порти

Файл: [`application/ports.py`](application/ports.py).

Обидва порти — `Protocol` без реалізації. Вони живуть у шарі Application і імпортують лише Domain.

```
class OrderRepositoryPort(Protocol):
    def save(self, booking: FlightBooking) -> None: ...


class NotificationPort(Protocol):
    def notify(self, booking: FlightBooking) -> None: ...
```

## Завдання 4. Адаптери та Use Case

| Що | Клас                           | Файл |
|---|--------------------------------|---|
| SQL-адаптер (єдиний з SQL і psycopg2) | `PsqlFlightBookingRepository`  | [`adapters/repositories.py`](adapters/repositories.py) |
| Адаптери сповіщень, реалізують `NotificationPort` | `EmailObserver`, `SmsObserver` | [`adapters/notifications.py`](adapters/notifications.py) |
| Use case | `PlaceFlightBookingUseCase`    | [`application/place_flight_booking.py`](application/place_flight_booking.py) |
| Composition root | —                              | [`main.py`](main.py) |

Use case отримує порти через конструктор і працює лише через них:

```
class PlaceFlightBookingUseCase:
    def __init__(self, repo: OrderRepositoryPort, notifiers: list[NotificationPort]):
        self._repo = repo
        self._notifiers = notifiers

    def execute(self, booking: FlightBooking) -> None:
        if not booking.is_valid:
            raise ValueError("Booking total must be > 0")
        self._repo.save(booking)
        for notifier in self._notifiers:
            notifier.notify(booking)
```

У `main.py` створюються конкретні адаптери й передаються в use case:

```
use_case = PlaceFlightBookingUseCase(
    repo=PsqlFlightBookingRepository(),
    notifiers=[EmailObserver(), SmsObserver()],
)
```

## Завдання 5. Тестованість без бази даних

| Що | Клас | Файл |
|---|---|---|
| Репозиторій у пам'яті | `InMemoryOrderRepository` | [`adapters/repositories.py`](adapters/repositories.py) |
| Тест use case без БД | `PlaceFlightBookingUseCaseTest` | [`tests/test_place_flight_booking.py`](tests/test_place_flight_booking.py) |

Тест збирає use case з `InMemoryOrderRepository` і фейковим `NotificationPort`.

```
def setUp(self):
    self.repo = InMemoryOrderRepository()
    self.notifier = FakeNotifier()
    self.use_case = PlaceFlightBookingUseCase(self.repo, [self.notifier])
```

Запуск тестів: `python -m unittest -v`.

### Архітектурна діаграма

![architecture](docs/architecture.png)

![Архітектурна діаграма](docs/architecture.png)

## AI Usage

| Інструмент ШІ | Список промптів або опис задачі, делегованої ШІ |
|---|---|
| Claude Code | 1. Реалізація завдань 2–5<br>2. Створення діаграми за допомогою PlantUML.<br>3. Делеговано ШІ задачу по оформленню звіту за прикладом попереднього завдання. |
