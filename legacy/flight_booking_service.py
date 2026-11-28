class FlightBookingService:
    def __init__(self, db_connection):
        self.db = db_connection  # прямий psycopg2-конектор

    def place_booking(self, booking):
        cursor = self.db.cursor()
        cursor.execute(
            "INSERT INTO flight_bookings (id, passenger_id, total) VALUES (%s, %s, %s)",
            (booking.id, booking.passenger_id, booking.total)
        )
        self.db.commit()
        # ... виклики EmailObserver/SmsObserver з Лабораторної №2 ...
