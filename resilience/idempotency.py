

class PaymentGateway:
    """Імітація банку: рахує фактичні списання."""

    def __init__(self):
        self.charges = 0

    def charge(self, booking_id: str, amount: float) -> str:
        self.charges += 1
        print(f"Charging {amount:.2f} for booking {booking_id}")
        return f"PAY-{self.charges:04d}"


class PaymentEndpoint:
    """Імітує POST /payment. Сховище — у реальності таблиця з UNIQUE(idempotency_key)."""

    def __init__(self, gateway: PaymentGateway):
        self._gateway = gateway
        self._results = {}  # idempotency_key -> збережена відповідь

    def post_payment(self, idempotency_key: str, body: dict) -> dict:
        if idempotency_key in self._results:  # повтор: повертаємо збережений результат, банк не викликаємо
            return self._results[idempotency_key]
        payment_id = self._gateway.charge(body["booking_id"], body["amount"])
        response = {"payment_id": payment_id, "status": "CAPTURED"}
        self._results[idempotency_key] = response
        return response
