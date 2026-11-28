from dataclasses import dataclass

from flights.observers import AnalyticsObserver, EmailObserver, SmsObserver
from flights.retry import ExponentialBackoffStrategy, FixedDelayStrategy, NoRetryStrategy
from flights.sender_factory import SenderFactory
from flights.service import FlightBookingService


@dataclass
class Passenger:
    name: str
    email: str
    phone: str
    wants_email: bool = True
    wants_sms: bool = True
    wants_push: bool = False


@dataclass
class Booking:
    id: str
    passenger: Passenger
    total: float


class UnstableNetwork:
    def __init__(self, failures: int):
        self.failures = failures

    def send(self, booking) -> None:
        if self.failures > 0:
            self.failures -= 1
            raise ConnectionError("network timeout")
        print(f"Delivered to {booking.passenger.name}")


def main() -> None:
    passenger = Passenger("Olena Koval", "olena@example.com", "+380671234567", wants_push=True)
    booking = Booking("BK-501", passenger, 189.0)

    print("=== Завдання 2: Observer (підписка один раз при налаштуванні) ===")
    service = FlightBookingService()
    service.subscribe(EmailObserver(ExponentialBackoffStrategy()))
    service.subscribe(SmsObserver(NoRetryStrategy()))
    service.subscribe(AnalyticsObserver())
    service.place_booking(booking)

    print("\n=== Завдання 3: Strategy при збоях мережі ===")
    print("ExponentialBackoff (Email), мережа падає 2 рази:")
    ExponentialBackoffStrategy().send(UnstableNetwork(failures=2).send, booking)
    print("NoRetry (SMS), мережа падає 1 раз:")
    NoRetryStrategy().send(UnstableNetwork(failures=1).send, booking)

    print("\n=== Завдання 4: SenderFactory + PushObserver + FixedDelayStrategy ===")
    factory = SenderFactory()
    service = FlightBookingService()
    for channel in ("email", "sms", "push"):
        service.subscribe(factory.create(channel))
    service.subscribe(AnalyticsObserver())
    service.place_booking(booking)
    print("FixedDelay (Push), мережа падає 1 раз:")
    FixedDelayStrategy().send(UnstableNetwork(failures=1).send, booking)


if __name__ == "__main__":
    main()
