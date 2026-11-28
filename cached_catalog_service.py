import time

from catalog_service import SlowCatalogService

TTL_SECONDS = 300  # 5 хвилин


class CachedCatalogService:
    def __init__(self, backend: SlowCatalogService, ttl_seconds: float = TTL_SECONDS):
        self._backend = backend
        self._ttl = ttl_seconds
        self._cache = {}  # title_id -> (expires_at, value)

    def get_title(self, title_id: str) -> dict:
        entry = self._cache.get(title_id)
        if entry is not None and entry[0] > time.monotonic():  # cache hit: бекенд не викликається
            return entry[1]

        value = self._backend.get_title(title_id)  # cache miss (або запис протух)
        self._cache[title_id] = (time.monotonic() + self._ttl, value)
        return value
