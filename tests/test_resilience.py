import threading
import time
import unittest

from resilience.bulkhead import inventory_pool, payment_pool
from resilience.circuit_breaker import CircuitBreaker, CircuitOpenError, State
from resilience.idempotency import PaymentEndpoint, PaymentGateway


class CircuitBreakerTest(unittest.TestCase):
    def test_all_four_transitions(self):
        cb = CircuitBreaker(failure_threshold=3, recovery_timeout=0.05)
        calls = []

        def failing():
            calls.append("fail")
            raise TimeoutError

        def healthy():
            calls.append("ok")
            return "ok"

        # 1. CLOSED -> OPEN після 3 послідовних невдач
        for _ in range(3):
            with self.assertRaises(TimeoutError):
                cb.call(failing)
        self.assertIs(cb.state, State.OPEN)

        # 2. OPEN: залежність НЕ викликається
        with self.assertRaises(CircuitOpenError):
            cb.call(healthy)
        self.assertEqual(len(calls), 3)

        # 3. OPEN -> HALF_OPEN після recovery_timeout; пробний виклик невдалий -> знову OPEN
        time.sleep(0.06)
        with self.assertRaises(TimeoutError):
            cb.call(failing)
        self.assertIs(cb.state, State.OPEN)

        # 4. HALF_OPEN -> CLOSED при успішному пробному виклику, лічильник з нуля
        time.sleep(0.06)
        self.assertEqual(cb.call(healthy), "ok")
        self.assertIs(cb.state, State.CLOSED)
        self.assertEqual(cb.failure_count, 0)


class BulkheadTest(unittest.TestCase):
    def test_hung_payment_pool_does_not_block_inventory(self):
        hang = threading.Event()
        for _ in range(2):  # усі потоки payment-пулу «зависли»
            payment_pool.submit(hang.wait)
        result = inventory_pool.submit(lambda: "seat 14A").result(timeout=1)  # інший пул працює
        self.assertEqual(result, "seat 14A")
        hang.set()


class IdempotencyTest(unittest.TestCase):
    def test_same_key_charges_exactly_once(self):
        gateway = PaymentGateway()
        api = PaymentEndpoint(gateway)
        body = {"booking_id": "BK-7Q2X9", "amount": 18950.0}
        first = api.post_payment("key-123", body)
        second = api.post_payment("key-123", body)  # повтор застосунку після розриву мережі
        self.assertEqual(gateway.charges, 1)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
