from domain.booking import FlightBooking

# import psycopg2


class PsqlFlightBookingRepository:
    """Зберігає бронювання в Postgres"""

    def save(self, booking: FlightBooking) -> None:
        print(f"[psycopg2] INSERT INTO flight_bookings (id, passenger_id, total) "
              f"VALUES ('{booking.id}', '{booking.passenger_id}', {booking.total})")

    # def __init__(self, connection):
    #     self._conn = connection
    #
    # def save(self, booking: FlightBooking) -> None:
    #     with self._conn.cursor() as cursor:
    #         cursor.execute(
    #             "INSERT INTO flight_bookings (id, passenger_id, total) VALUES (%s, %s, %s)",
    #             (booking.id, booking.passenger_id, booking.total),
    #         )
    #     self._conn.commit()


####################################################################################################
# Завдання 5
####################################################################################################

class InMemoryOrderRepository:
    """Зберігає бронювання у списку в пам'яті"""

    def __init__(self):
        self.bookings: list[FlightBooking] = []

    def save(self, booking: FlightBooking) -> None:
        self.bookings.append(booking)
