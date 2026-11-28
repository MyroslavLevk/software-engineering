class FlightBookingService:
    def place_booking(self, booking):

        # ... логіка збереження бронювання ...

        # Сповіщення "у лоб" - порушення OCP та SRP
        if booking.passenger.wants_email:
            print(f"Sending EMAIL to {booking.passenger.email}: booking confirmed")

        if booking.passenger.wants_sms:
            print(f"Sending SMS to {booking.passenger.phone}: booking confirmed")

        # Аналітику додали окремим патчем прямо тут
        print(f"[ANALYTICS] booking {booking.id} placed, total={booking.total}")
        # Якщо надсилання email не вдалось - просто мовчки ігноруємо
