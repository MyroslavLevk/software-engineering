from abc import ABC, abstractmethod

from .retry import RetryStrategy


class OrderObserver(ABC):
    @abstractmethod
    def notify(self, booking) -> None: ...


class EmailObserver(OrderObserver):
    def __init__(self, retry: RetryStrategy):
        self._retry = retry

    def notify(self, booking) -> None:
        if booking.passenger.wants_email:
            self._retry.send(self.send_email, booking)

    def send_email(self, booking) -> None:
        print(f"Sending EMAIL to {booking.passenger.email}: booking confirmed")


class SmsObserver(OrderObserver):
    def __init__(self, retry: RetryStrategy):
        self._retry = retry

    def notify(self, booking) -> None:
        if booking.passenger.wants_sms:
            self._retry.send(self.send_sms, booking)

    def send_sms(self, booking) -> None:
        print(f"Sending SMS to {booking.passenger.phone}: booking confirmed")


class AnalyticsObserver(OrderObserver):
    def notify(self, booking) -> None:
        print(f"[ANALYTICS] booking {booking.id} placed, total={booking.total}")


####################################################################################################
# Завдання 4: додана логіка
####################################################################################################

class PushObserver(OrderObserver):
    def __init__(self, retry: RetryStrategy):
        self._retry = retry

    def notify(self, booking) -> None:
        if booking.passenger.wants_push:
            self._retry.send(self.send_push, booking)

    def send_push(self, booking) -> None:
        print(f"Sending PUSH to {booking.passenger.name}: booking confirmed")
