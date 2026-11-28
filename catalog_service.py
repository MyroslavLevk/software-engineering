# catalog_service.py -- НАДАНО, не змінювати цей файл
import time


class SlowCatalogService:
    """Емулює похід у реляційну базу даних каталогу фільмів: кожен виклик -- 150 мс затримки."""

    def __init__(self):
        self._db = {f"title-{i}": {"id": f"title-{i}", "rental_price": 100 + i} for i in range(1, 51)}
        self.db_calls = 0

    def get_title(self, title_id: str) -> dict:
        time.sleep(0.15)                 # імітація повільного SELECT
        self.db_calls += 1
        return self._db.get(title_id)
