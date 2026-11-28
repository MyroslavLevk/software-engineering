import random
import time


class TransientError(Exception):
    """Тимчасова помилка (таймаут, 503)"""


def retry(fn, max_attempts: int = 5, base_delay: float = 0.1, max_delay: float = 2.0):
    for attempt in range(max_attempts):
        try:
            return fn()
        except TransientError as e:  # інші винятки (ValueError) летять одразу, без повторів
            if attempt == max_attempts - 1:
                raise
            backoff = min(base_delay * 2 ** attempt, max_delay)
            delay = random.uniform(0, backoff)  # full jitter
            print(f"  attempt {attempt + 1} failed: {e}; sleeping {delay * 1000:6.1f} ms (backoff {backoff * 1000:6.1f} ms)")
            time.sleep(delay)
