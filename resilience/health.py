import time


class CheckInService:
    def __init__(self, db, seat_inventory):
        self.db = db
        self.seat_inventory = seat_inventory
        self.accepting = True
        self.in_flight = 0

    # /health/live: «процес живий і не завис»
    def live(self) -> int:
        return 200

    # /health/ready: «можу обслуговувати трафік зараз»
    def ready(self) -> int:
        ok = self.accepting and self.db.ping() and self.seat_inventory.ping()
        return 200 if ok else 503

    def on_sigterm(self):
        print("1. SIGTERM отримано")
        self.accepting = False
        print("2. /health/ready = 503: балансувальник прибирає под з ротації")
        while self.in_flight > 0:
            time.sleep(0.05)
        print("3. in-flight запити завершено")
        print("4. пули з'єднань до БД і SeatInventoryService закрито, процес завершується")
