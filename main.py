from dataclasses import dataclass, field

from inventory.discounts import CorporateContractDiscount, StandardContractDiscount, VipContractDiscount
from inventory.notifiers import EmailNotifier, SmsNotifier
from inventory.payments import CreditCardPaymentProcessor, CryptoPaymentProcessor, PayPalPaymentProcessor
from inventory.repositories import MySQLOrderRepository
from inventory.service import OrderService


# Тестові дані для демонстрації: замовлення з тими полями, які використовує OrderService
@dataclass
class Item:
    name: str
    price: float


@dataclass
class RestockOrder:
    id: str
    contract_type: str
    manager_email: str
    manager_phone: str
    items: list[Item] = field(default_factory=list)


def build_basic_service() -> OrderService:
    """Завдання 2"""
    return OrderService(
        discount_strategies=[VipContractDiscount(), StandardContractDiscount()],
        payment_processors=[CreditCardPaymentProcessor(), CryptoPaymentProcessor()],
        repository=MySQLOrderRepository(),
        notifier=EmailNotifier(),
    )


def build_extended_service() -> OrderService:
    """Завдання 3: Corporate, PayPal і SMS"""
    return OrderService(
        discount_strategies=[VipContractDiscount(), StandardContractDiscount(), CorporateContractDiscount()],
        payment_processors=[CreditCardPaymentProcessor(), CryptoPaymentProcessor(), PayPalPaymentProcessor()],
        repository=MySQLOrderRepository(),
        notifier=SmsNotifier(),
    )


def main() -> None:
    items = [Item("PALLET-01", 600.0), Item("SHELF-22", 160.0)]

    print("=== Завдання 2: VIP-контракт, оплата CreditCard, Email ===")
    vip_order = RestockOrder("R-1001", "VIP", "manager@warehouse.com", "+380501112233", items)
    build_basic_service().process_order(vip_order, "CreditCard")

    print("\n=== Завдання 3: Corporate-контракт, оплата PayPal, SMS ===")
    corp_order = RestockOrder("R-1002", "Corporate", "manager@warehouse.com", "+380501112233", items)
    build_extended_service().process_order(corp_order, "PayPal")


if __name__ == "__main__":
    main()
