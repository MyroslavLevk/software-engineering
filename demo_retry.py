from resilience.retry import TransientError, retry

N_FAILURES = 4


class FlakySeatInventory:
    def __init__(self, failures: int):
        self.failures_left = failures

    def reserve(self):
        if self.failures_left > 0:
            self.failures_left -= 1
            raise TransientError("SeatInventoryService 503")
        return "seat 1A reserved"


if __name__ == "__main__":
    for run in (1, 2):
        print(f"--- run {run}: service fails first {N_FAILURES} calls ---")
        print("  ->", retry(FlakySeatInventory(N_FAILURES).reserve, max_attempts=6, base_delay=0.1, max_delay=1.0))
