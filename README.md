# Лабораторна робота №2

## Завдання 1. Аналіз та Code Review

Вихідний код: [`legacy/flight_booking_service.py`](legacy/flight_booking_service.py).

```
class FlightBookingService:
    def place_booking(self, booking):
        # ... логіка збереження бронювання ...
        # Сповіщення "у лоб" -- порушення OCP та SRP
        if booking.passenger.wants_email:
            print(f"Sending EMAIL to {booking.passenger.email}: booking confirmed")
        if booking.passenger.wants_sms:
            print(f"Sending SMS to {booking.passenger.phone}: booking confirmed")
        # Аналітику додали окремим патчем прямо тут
        print(f"[ANALYTICS] booking {booking.id} placed, total={booking.total}")
        # Якщо надсилання email не вдалось -- просто мовчки ігноруємо
```

### S: Single Responsibility Principle — порушено

Метод `place_booking` має багато відповідальностей:

- попередні з 1 лабораторної роботи;
- збереження бронювання;
- Email-повідомлення;
- SMS-повідомлення;
- аналітика.

Будь-яка зміна каналу чи формату аналітики вимагає редагувати ядро бронювання.

### O: Open/Closed Principle — порушено

Канали зашиті послідовністю `if`. Щоб додати щось нове, доводиться редагувати
вже протестований метод `place_booking`. Логіки повторів немає, а якщо її додати сюди ж,
з'являться нові `if` для кожного каналу.

### L: Liskov Substitution Principle — не порушено

У коді немає наслідування, тому немає підкласів, які могли б неправильно замінити базовий клас.

### I: Interface Segregation Principle — не порушено

Інтерфейсів немає взагалі, тому немає й «товстого» інтерфейсу, який змушував би клієнта залежати від зайвих методів.

### D: Dependency Inversion Principle — порушено

- бізнес-логіка бронювання, тобто верхній рівень, напряму викликає конкретні способи доставки, тобто низький рівень;
- немає абстракції каналу, тому Email чи SMS неможливо підмінити.

### Обрані патерни

1. **_Observer_**: на одну подію реагує кілька незалежних отримувачів.
   Сервіс знає лише інтерфейс `OrderObserver`, тому новий канал підключається підпискою, без зміни сервісу.
2. **_Strategy_**: логіка повторних спроб при збої має кілька варіантів: Email можна повторити пізніше,
   а SMS — ні, бо кожна спроба коштує грошей. Кожен варіант винесено в окремий клас зі спільним інтерфейсом
   `RetryStrategy`, а Observer лише викликає `send` у стратегії, яку отримав через конструктор.
   Тому нову політику повторів можна додати новим класом і підставити будь-якому каналу, не змінюючи сам Observer.

---

## Завдання 2. Observer

Файли: [`flights/service.py`](flights/service.py), [`flights/observers.py`](flights/observers.py).

`FlightBookingService` є Subject: зберігає список підписників і в `place_booking` викликає `notify` у кожного.
`EmailObserver`, `SmsObserver`, `AnalyticsObserver` реалізують інтерфейс `OrderObserver`.

```
class FlightBookingService:
    def __init__(self):
        self._observers: list[OrderObserver] = []

    def subscribe(self, observer: OrderObserver) -> None:
        self._observers.append(observer)

    def place_booking(self, booking) -> None:
        print(f"Saving booking {booking.id}...")
        for observer in self._observers:
            observer.notify(booking)
```

Підписка виконується один раз у [`main.py`](main.py):

```
service = FlightBookingService()
service.subscribe(EmailObserver(ExponentialBackoffStrategy()))
service.subscribe(SmsObserver(NoRetryStrategy()))
service.subscribe(AnalyticsObserver())
```

## Завдання 3. Strategy

Файл: [`flights/retry.py`](flights/retry.py).

| Стратегія | Канал | Поведінка |
|---|---|---|
| `ExponentialBackoffStrategy` | Email | повтори з подвоєнням паузи: 0.2 → 0.4 → 0.8 с |
| `NoRetryStrategy` | SMS | одна спроба, без повторів |

Observer отримує стратегію через конструктор і надсилає лише через неї:

```
class EmailObserver(OrderObserver):
    def __init__(self, retry: RetryStrategy):
        self._retry = retry

    def notify(self, booking) -> None:
        if booking.passenger.wants_email:
            self._retry.send(self.send_email, booking)
```

## Завдання 4. Розширення функціоналу

| Новий функціонал | Клас | Файл |
|---|---|---|
| Push-повідомлення | `PushObserver` | [`flights/observers.py`](flights/observers.py) |
| Повтори з фіксованою паузою | `FixedDelayStrategy` | [`flights/retry.py`](flights/retry.py) |
| Factory Method | `SenderFactory` | [`flights/sender_factory.py`](flights/sender_factory.py) |

`PushObserver` і `FixedDelayStrategy` дописано в кінець модулів, `SenderFactory` винесено в окремий файл.
`PushObserver`, як і Email та SMS, сам перевіряє згоду пасажира (`wants_push`, за замовчуванням `False`).

Підключення в [`main.py`](main.py): фабрика за назвою каналу повертає готовий Observer зі стратегією.

```
factory = SenderFactory()
service = FlightBookingService()
for channel in ("email", "sms", "push"):
    service.subscribe(factory.create(channel))
service.subscribe(AnalyticsObserver())
```

Існуючі класи Завдань 2–3 не довелося змінювати, бо:
1. `FlightBookingService` залежить лише від `OrderObserver`, тому `PushObserver` підключається звичайною підпискою.
2. Observer'и залежать лише від `RetryStrategy`, тому `FixedDelayStrategy` передається через конструктор.
3. Вибір «канал + стратегія» зосереджено в новому класі `SenderFactory`.

## Завдання 5. UML-діаграма класів

![class_diagram](docs/class_diagram.png)

![UML-діаграма класів](docs/class_diagram.png)

## AI Usage

| Інструмент ШІ | Список промптів або опис задачі, делегованої ШІ |
|---|---|
| Claude Code | 1. Реалізація завдань 2, 3, 4<br>2. Створення діаграми за допомогою PlantUML.<br>3. Делеговано ШІ задачу по оформленню звіту за прикладом попереднього завдання. |
