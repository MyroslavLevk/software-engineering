from abc import ABC, abstractmethod


class OrderRepository(ABC):
    @abstractmethod
    def save(self, order, total: float) -> None: ...


class MySQLOrderRepository(OrderRepository):
    def save(self, order, total: float) -> None:
        print(f"Saving restock order {order.id} (total {total:.2f}) to MySQL Database...")
