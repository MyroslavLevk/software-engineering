class BaggageFeeCalculator:
    """Додатковий багаж до 23 кг включно провозиться безкоштовно."""

    FREE_WEIGHT_LIMIT_KG = 23
    EXCESS_BAGGAGE_FEE = 1500.0  # грн

    def calculate(self, weight_kg: float) -> float:
        """Повертає плату за додатковий багаж вагою weight_kg."""
        if weight_kg <= self.FREE_WEIGHT_LIMIT_KG:
            return 0.0
        return self.EXCESS_BAGGAGE_FEE
