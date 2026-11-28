# Лабораторна робота №1

## Завдання 1. Аналіз та Code Review

```
class OrderProcessor:
    def process_order(self, order, payment_type):
        # 1. Валідація замовлення
        if len(order.items) == 0:
            raise Exception("Order is empty")
            
        # 2. Розрахунок знижки (порушення OCP)
        discount = 0
        if order.customer_type == "VIP":
            discount = 0.2
        elif order.customer_type == "Standard":
            discount = 0.05
            
        total = sum(item.price for item in order.items) * (1 - discount)
        
        # 3. Оплата (порушення OCP та DIP)
        if payment_type == "CreditCard":
            print(f"Processing credit card payment for {total}")
            # Stripe API call...
        elif payment_type == "Crypto":
            print(f"Processing crypto payment for {total}")
            # Coinbase API call...
            
        # 4. Збереження в базу (порушення SRP та DIP)
        print(f"Saving order {order.id} to MySQL Database...")
        
        # 5. Відправка повідомлення (порушення SRP)
        print(f"Sending Email to {order.customer_email}: Your order is processed.")
```
### S: Single Responsibility Principle — порушено

Один метод має п'ять різних відповідальностей:

- Валідація;
- Знижки;
- Оплата;
- Збереження;
- Нотифікація.

Тобто клас має п'ять "причин для зміни». 
Будь-яка правка вимагає редагувати той самий метод і ризикує зламати певну частину.

### O: Open/Closed Principle — порушено

Принцип порушено у обох ланцюжках `if/elif`, а також жорстко зашитий канал Email. Це призводить до проблеми,
яка полягає у додаванні нового контракт, новий вид оплати тощо. Доводиться редагувати вже протестований код
і додавати нові гілки `elif`. Кожна така правка ризикує зламати наявні сценарії, а метод може росте нескінченно.

### L: Liskov Substitution Principle — не порушено

### I: Interface Segregation Principle — порушено

Маємо лише 1 переповнений метод. Тобто, якщо потрібно виконати лише одну окрему дію 
(наприклад, порахувати суму зі знижкою), клієнт змушений викликати весь процес.
Немає вузьких інтерфейсів, які відповідали б потребам різних клієнтів. 

### D: Dependency Inversion Principle — порушено

- бізнес-логіка, тобто верхній рівень, напряму залежить від технічних деталей, тобто від низького рівня;
- пряма залежність від бази даних;
- пряма залежність від Email-каналу.

---

## Завдання 2. Рефакторинг

Початковий клас: [`legacy/inventory_order_processor.py`](legacy/inventory_order_processor.py).
Результат рефакторингу: пакет [`inventory/`](inventory/).

Кожну з п'яти відповідальностей legacy-методу винесено окремо, а головний клас
[`OrderService`](inventory/service.py) лише координує кроки й делегує їх абстракціям.

| Відповідальність у legacy | Абстракція | Реалізації | Файл |
|---|---|---|---|
| Знижка за типом контракту (`if/elif`) | `DiscountStrategy` | `VipContractDiscount`, `StandardContractDiscount` | [`inventory/discounts.py`](inventory/discounts.py) |
| Оплата (`if/elif`) | `PaymentProcessor` | `CreditCardPaymentProcessor`, `CryptoPaymentProcessor` | [`inventory/payments.py`](inventory/payments.py) |
| Збереження в MySQL | `OrderRepository` | `MySQLOrderRepository` | [`inventory/repositories.py`](inventory/repositories.py) |
| Email-повідомлення | `Notifier` | `EmailNotifier` | [`inventory/notifiers.py`](inventory/notifiers.py) |

### Стратегії знижок

Кожен тип контракту - це окремий клас-стратегія, який сам знає свої параметри (`contract_type` і `rate`):

```
class DiscountStrategy(ABC):
    @property
    @abstractmethod
    def contract_type(self) -> str: ...

    @property
    @abstractmethod
    def rate(self) -> float: ...


class VipContractDiscount(DiscountStrategy):
    contract_type = "VIP"
    rate = 0.20
```

### `OrderService`

`OrderService` отримує всі залежності через конструктор і імпортує лише абстракції:

```
class OrderService:
    def __init__(
        self,
        discount_strategies: Iterable[DiscountStrategy],
        payment_processors: Iterable[PaymentProcessor],
        repository: OrderRepository,
        notifier: Notifier,
    ):
        self._discounts = {d.contract_type: d for d in discount_strategies}
        self._payment_processors = {p.method: p for p in payment_processors}
        self._repository = repository
        self._notifier = notifier
```

Метод `process_order` виконує ті самі 5 кроків, що й legacy: валідацію, знижку, оплату, збереження й нотифікацію.

## Завдання 3. Розширення функціоналу

| Новий функціонал | Клас | Файл |
|---|---|---|
| Знижка для корпоративного контракту | `CorporateContractDiscount` | [`inventory/discounts.py`](inventory/discounts.py) |
| Оплата через PayPal | `PayPalPaymentProcessor` | [`inventory/payments.py`](inventory/payments.py) |
| SMS-повідомлення | `SmsNotifier` | [`inventory/notifiers.py`](inventory/notifiers.py) |

## Завдання 4. UML-діаграма класів

![class_diagram](docs/class_diagram.png)

## AI Usage

| Інструмент ШІ | Список промптів або опис задачі, делегованої ШІ |
|---|---|
| Claude Code | 1. Реалізація завдання 2, 3<br>2. Створення діаграми за допомогою plantulm.<br>3. Делеговано ШІ задачу по оформленню звіту за прикладом власного оформлення. |
