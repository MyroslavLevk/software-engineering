from domain.booking import FlightBooking

from .ports import NotificationPort, OrderRepositoryPort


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
