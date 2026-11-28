from .observers import OrderObserver


class FlightBookingService:
    """Subject: зберігає підписників і сповіщає їх"""

    def __init__(self):
        self._observers: list[OrderObserver] = []

    def subscribe(self, observer: OrderObserver) -> None:
        self._observers.append(observer)

    def place_booking(self, booking) -> None:
        print(f"Saving booking {booking.id}...")
        for observer in self._observers:
            observer.notify(booking)
