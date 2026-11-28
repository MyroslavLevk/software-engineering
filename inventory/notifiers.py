from abc import ABC, abstractmethod


class Notifier(ABC):
    @abstractmethod
    def notify(self, order, message: str) -> None: ...


class EmailNotifier(Notifier):
    def notify(self, order, message: str) -> None:
        print(f"Sending Email to {order.manager_email}: {message}")


####################################################################################################
# Завдання 3: додана логіка
####################################################################################################

class SmsNotifier(Notifier):
    def notify(self, order, message: str) -> None:
        print(f"Sending SMS to {order.manager_phone}: {message}")
