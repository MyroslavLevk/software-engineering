"""
DOMAIN LAYER — бронювання рейсу.

Жодних зовнішніх залежностей, за жодних обставин
"""
from dataclasses import dataclass


@dataclass
class FlightBooking:
    id: str
    passenger_id: str
    total: float

    @property
    def is_valid(self) -> bool:
        """Бізнес-правило"""
        return self.total > 0
