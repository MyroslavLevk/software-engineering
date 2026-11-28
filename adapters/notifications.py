"""ADAPTERS — EmailObserver і SmsObserver з Лабораторної №2, що реалізують NotificationPort."""
from application.ports import NotificationPort
from domain.booking import FlightBooking


class EmailObserver(NotificationPort):
    def notify(self, booking: FlightBooking) -> None:
        print(f"Sending EMAIL to passenger {booking.passenger_id}: booking {booking.id} confirmed")


class SmsObserver(NotificationPort):
    def notify(self, booking: FlightBooking) -> None:
        print(f"Sending SMS to passenger {booking.passenger_id}: booking {booking.id} confirmed")
