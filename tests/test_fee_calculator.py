from hypothesis import given, settings
from hypothesis import strategies as st

from baggage.fee_calculator import BaggageFeeCalculator


# Існуючі тести

def test_fee_below_limit():
    calc = BaggageFeeCalculator()
    assert calc.calculate(15) == 0


def test_fee_above_limit():
    calc = BaggageFeeCalculator()
    assert calc.calculate(30) == 1500


####################################################################################################
# Завдання 1
####################################################################################################

def test_fee_at_limit_is_free():
    calc = BaggageFeeCalculator()
    assert calc.calculate(23) == 0


####################################################################################################
# Завдання 3: property-based тест на інваріант
####################################################################################################

calc = BaggageFeeCalculator()
LIMIT = BaggageFeeCalculator.FREE_WEIGHT_LIMIT_KG

# Будь-яка вага від 0 до 100 кг, включно з дробовими значеннями
weights = st.floats(min_value=0, max_value=100, allow_nan=False, allow_infinity=False)


@settings(max_examples=1000)
@given(weight=weights)
def test_fee_is_never_negative(weight):
    """Інваріант (а): плата за багаж ніколи не буває від'ємною"""
    assert calc.calculate(weight) >= 0


@settings(max_examples=2000)
@given(weight=st.floats(min_value=0, max_value=LIMIT, allow_nan=False))
def test_any_weight_up_to_limit_is_free(weight):
    """Інваріант (б): для будь-якої ваги 0 <= weight_kg <= 23 плата завжди рівно 0.0"""
    assert calc.calculate(weight) == 0.0


@settings(max_examples=1000)
@given(a=weights, b=weights)
def test_fee_is_monotonic_in_weight(a, b):
    """Інваріант (в): плата монотонно НЕ спадає зі збільшенням ваги"""
    lighter, heavier = sorted((a, b))
    assert calc.calculate(lighter) <= calc.calculate(heavier)


####################################################################################################
# Завдання 4: тести, дописані після мутаційного тестування
####################################################################################################

def test_fee_just_above_limit_is_charged():
    """Вбиває мутант FREE_WEIGHT_LIMIT_KG = 23 -> 24: межа має бути рівно 23 кг"""
    calc = BaggageFeeCalculator()
    assert calc.calculate(23.1) == 1500
    assert calc.calculate(24) == 1500
