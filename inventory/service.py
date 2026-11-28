from collections.abc import Iterable

from .discounts import DiscountStrategy
from .notifiers import Notifier
from .payments import PaymentProcessor
from .repositories import OrderRepository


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

    def process_order(self, order, payment_type: str) -> None:
        # 1. Валідація
        if len(order.items) == 0:
            raise ValueError("Order is empty")

        # 2. Знижка
        strategy = self._discounts.get(order.contract_type)
        discount = strategy.rate if strategy else 0
        total = sum(item.price for item in order.items) * (1 - discount)

        # 3. Оплата
        processor = self._payment_processors.get(payment_type)
        if processor is None:
            raise ValueError(f"Unsupported payment type: {payment_type}")
        processor.pay(total, order.id)

        # 4. Збереження
        self._repository.save(order, total)

        # 5. Нотифікація
        self._notifier.notify(order, "Restock order is processed.")
