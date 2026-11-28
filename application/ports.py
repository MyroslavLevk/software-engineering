from typing import Protocol

from domain.booking import FlightBooking


class OrderRepositoryPort(Protocol):
    def save(self, booking: FlightBooking) -> None: ...


class NotificationPort(Protocol):
    def notify(self, booking: FlightBooking) -> None: ...
