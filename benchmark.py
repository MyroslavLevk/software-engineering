import random
import time

from cached_catalog_service import CachedCatalogService
from catalog_service import SlowCatalogService

N_REQUESTS = 600
HOT = [f"title-{i}" for i in range(1, 11)]  # 10 «гарячих» тайтлів
COLD = [f"title-{i}" for i in range(11, 51)]  # решта 40


def make_workload(n: int) -> list[str]:
    rnd = random.Random(42)
    return [rnd.choice(HOT) if rnd.random() < 0.8 else rnd.choice(COLD) for _ in range(n)]


def run(name: str, service, backend: SlowCatalogService, workload: list[str]) -> None:
    start = time.perf_counter()
    for title_id in workload:
        service.get_title(title_id)
    total = time.perf_counter() - start
    print(f"{name:<28} total = {total:6.2f} s   avg latency = {1000 * total / len(workload):7.2f} ms"
          f"   db_calls = {backend.db_calls}")


if __name__ == "__main__":
    workload = make_workload(N_REQUESTS)

    direct = SlowCatalogService()
    run("Direct SlowCatalogService", direct, direct, workload)

    backend = SlowCatalogService()
    run("CachedCatalogService", CachedCatalogService(backend), backend, workload)
