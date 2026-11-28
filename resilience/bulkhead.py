"""Завдання 4.1: Bulkhead — окремі ізольовані пули потоків для кожної залежності."""
from concurrent.futures import ThreadPoolExecutor

payment_pool = ThreadPoolExecutor(max_workers=2, thread_name_prefix="payment")
inventory_pool = ThreadPoolExecutor(max_workers=2, thread_name_prefix="seat-inventory")
