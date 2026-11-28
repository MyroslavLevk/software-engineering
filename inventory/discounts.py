from abc import ABC, abstractmethod


class DiscountStrategy(ABC):
    """Знижка для одного типу контракту."""
    @property
    @abstractmethod
    def contract_type(self) -> str: ...

    @property
    @abstractmethod
    def rate(self) -> float: ...


class VipContractDiscount(DiscountStrategy):
    contract_type = "VIP"
    rate = 0.20


class StandardContractDiscount(DiscountStrategy):
    contract_type = "Standard"
    rate = 0.05


####################################################################################################
# Завдання 3: додана логіка
####################################################################################################

class CorporateContractDiscount(DiscountStrategy):
    contract_type = "Corporate"
    rate = 0.30
