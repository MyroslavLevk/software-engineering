from abc import ABC, abstractmethod


class PaymentProcessor(ABC):
    @property
    @abstractmethod
    def method(self) -> str:
        """Назва способу оплати"""

    @abstractmethod
    def pay(self, amount: float, order_id: str) -> str:
        """Проводить оплату"""


class CreditCardPaymentProcessor(PaymentProcessor):
    method = "CreditCard"

    def pay(self, amount: float, order_id: str) -> str:
        print(f"Processing credit card payment for {amount:.2f}")
        return f"stripe-{order_id}"


class CryptoPaymentProcessor(PaymentProcessor):
    method = "Crypto"

    def pay(self, amount: float, order_id: str) -> str:
        print(f"Processing crypto payment for {amount:.2f}")
        return f"coinbase-{order_id}"


####################################################################################################
# Завдання 3: додана логіка
####################################################################################################

class PayPalPaymentProcessor(PaymentProcessor):
    method = "PayPal"

    def pay(self, amount: float, order_id: str) -> str:
        print(f"Processing PayPal payment for {amount:.2f}")
        return f"paypal-{order_id}"
