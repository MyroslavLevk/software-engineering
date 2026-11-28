import time
from abc import ABC, abstractmethod


class RetryStrategy(ABC):
    @abstractmethod
    def send(self, sender, booking) -> None:
        """Надсилає повідомлення з повторними спробами при збої"""


class ExponentialBackoffStrategy(RetryStrategy):
    """Для Email: повторює спроби, щоразу подвоюючи паузу."""

    def __init__(self, max_attempts: int = 3, base_delay: float = 0.2):
        self._max_attempts = max_attempts
        self._base_delay = base_delay

    def send(self, sender, booking) -> None:
        for attempt in range(self._max_attempts):
            try:
                sender(booking)
                return
            except ConnectionError:
                delay = self._base_delay * 2 ** attempt
                print(f"  attempt {attempt + 1} failed, retry in {delay:.1f}s")
                time.sleep(delay)
        print("  all attempts failed")


class NoRetryStrategy(RetryStrategy):
    """Для SMS: лише одна спроба."""

    def send(self, sender, booking) -> None:
        try:
            sender(booking)
        except ConnectionError:
            print("  failed, no retry")


####################################################################################################
# Завдання 4: додана логіка
####################################################################################################

class FixedDelayStrategy(RetryStrategy):
    """Повторює спроби з однаковою паузою"""

    def __init__(self, max_attempts: int = 3, delay: float = 0.2):
        self._max_attempts = max_attempts
        self._delay = delay

    def send(self, sender, booking) -> None:
        for attempt in range(self._max_attempts):
            try:
                sender(booking)
                return
            except ConnectionError:
                print(f"  attempt {attempt + 1} failed, retry in {self._delay:.1f}s")
                time.sleep(self._delay)
        print("  all attempts failed")
