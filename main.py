from adapters.notifications import EmailObserver, SmsObserver
from adapters.repositories import PsqlFlightBookingRepository
from application.place_flight_booking import PlaceFlightBookingUseCase
from domain.booking import FlightBooking


def main() -> None:
    use_case = PlaceFlightBookingUseCase(
        repo=PsqlFlightBookingRepository(),
        notifiers=[EmailObserver(), SmsObserver()],
    )

    print("=== Коректне бронювання ===")
    use_case.execute(FlightBooking("BK-701", "P-17", 189.0))

    print("\n=== Бронювання з total = 0 ===")
    try:
        use_case.execute(FlightBooking("BK-702", "P-17", 0))
    except ValueError as e:
        print(f"Відхилено бізнес-правилом Domain: {e}")


if __name__ == "__main__":
    main()
