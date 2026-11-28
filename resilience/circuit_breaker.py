import time
from enum import Enum


class State(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitOpenError(Exception):
    """Виклик відхилено без звернення до залежності: ланцюг розімкнено."""


class CircuitBreaker:
    def __init__(self, failure_threshold: int = 5, recovery_timeout: float = 30.0):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.state = State.CLOSED
        self.failure_count = 0
        self.opened_at = 0.0

    def call(self, fn):
        if self.state is State.OPEN:
            if time.monotonic() - self.opened_at < self.recovery_timeout:
                raise CircuitOpenError("circuit open")  # залежність НЕ викликається
            self.state = State.HALF_OPEN  # минув recovery_timeout: рівно один пробний виклик

        try:
            result = fn()
        except Exception:
            self._on_failure()
            raise
        self.failure_count = 0
        self.state = State.CLOSED  # успіх -> CLOSED
        return result

    def _on_failure(self):
        self.failure_count += 1
        if self.state is State.HALF_OPEN or self.failure_count >= self.failure_threshold:
            self.state = State.OPEN
            self.opened_at = time.monotonic()
            self.failure_count = 0  # після повернення в OPEN рахуємо з нуля
