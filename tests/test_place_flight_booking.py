import unittest

from adapters.repositories import InMemoryOrderRepository
from application.place_flight_booking import PlaceFlightBookingUseCase
from domain.booking import FlightBooking


class FakeNotifier:
    """Запам'ятовує, про які бронювання його сповістили."""

    def __init__(self):
        self.received: list[str] = []

    def notify(self, booking: FlightBooking) -> None:
        self.received.append(booking.id)


class PlaceFlightBookingUseCaseTest(unittest.TestCase):
    def setUp(self):
        self.repo = InMemoryOrderRepository()
        self.notifier = FakeNotifier()
        self.use_case = PlaceFlightBookingUseCase(self.repo, [self.notifier])

    def test_valid_booking_is_saved_and_notified(self):
        self.use_case.execute(FlightBooking("BK-1", "P-1", 150.0))
        self.assertEqual([b.id for b in self.repo.bookings], ["BK-1"])
        self.assertEqual(self.notifier.received, ["BK-1"])

    def test_booking_with_zero_total_is_rejected(self):
        with self.assertRaises(ValueError):
            self.use_case.execute(FlightBooking("BK-2", "P-1", 0))
        self.assertEqual(self.repo.bookings, [])
        self.assertEqual(self.notifier.received, [])


if __name__ == "__main__":
    unittest.main()
