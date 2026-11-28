# SkyBazaar: фрагмент монолітного коду, який щотижня редагують одразу дві-три команди
class BookingService:
    def place_booking(self, flight_id, passenger, fare_class):
        flight = self.db.get_flight(flight_id)
        total = flight.base_fare_usd * FARE_MULTIPLIER[fare_class]       # Booking (ціноутворення)

        txn = self.payment_gateway.charge(passenger.card, total)         # Payment

        booking = self.db.create_booking(passenger, flight_id, fare_class, total, txn.id)

        if flight.departure_at - now() < timedelta(hours=24):            # Check-In
            booking.seat_number = self.seat_allocator.auto_assign(flight.seat_map_layout)

        self.email_client.send(passenger.email, "Booking confirmed")     # Notifications

        return booking
