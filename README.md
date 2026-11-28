# Лабораторна робота №4

Варіант 4: `BaggageFeeCalculator`. Специфікація: «додатковий багаж до 23 кг включно провозиться безкоштовно».

Код класу: [`baggage/fee_calculator.py`](baggage/fee_calculator.py). 
Усі тести: [`tests/test_fee_calculator.py`](tests/test_fee_calculator.py).

У варіанті баг: >23 кг провозиться за плату, але умова в коді `weight_kg < 23` замість `weight_kg <= 23`. 
Тобто для рівно 23 кг код іде в гілку платного багажу, хоча специфікація «включно» вимагає безкоштовного провезення.

## 1. RED: текст помилки

```
def test_fee_at_limit_is_free():
    calc = BaggageFeeCalculator()
    assert calc.calculate(23) == 0
```

Вивід pytest до виправлення:

```
..F                                                                      [100%]
================================== FAILURES ===================================
__________________________ test_fee_at_limit_is_free __________________________

    def test_fee_at_limit_is_free():
        calc = BaggageFeeCalculator()
>       assert calc.calculate(23) == 0
E       assert 1500.0 == 0
E        +  where 1500.0 = calculate(23)
E        +    where calculate = <baggage.fee_calculator.BaggageFeeCalculator object at 0x00000298ECFAFBB0>.calculate

tests\test_fee_calculator.py:25: AssertionError
=========================== short test summary info ===========================
FAILED tests/test_fee_calculator.py::test_fee_at_limit_is_free - assert 1500....
1 failed, 2 passed, 5 deselected in 0.50s
```

Причина: умова `weight_kg < 23` строга, тому для рівно 23 кг вона хибна і код іде в гілку платного багажу.
Хоча бізнес-правило вимагає «включно», тобто `weight_kg <= 23`.

## 2. GREEN:

Було:
```
if weight_kg < self.FREE_WEIGHT_LIMIT_KG:
```

Стало:
```
if weight_kg <= self.FREE_WEIGHT_LIMIT_KG:
```

Усі тести зелені.

```
tests/test_fee_calculator.py::test_fee_below_limit PASSED                [ 33%]
tests/test_fee_calculator.py::test_fee_above_limit PASSED                [ 66%]
tests/test_fee_calculator.py::test_fee_at_limit_is_free PASSED           [100%]

============================== 3 passed in 0.36s ==============================
```

## 3. Property-based тест та Інваріант

Інваріант (б) обрано, бо він дослівно кодує бізнес-специфікацію «до 23 кг включно безкоштовно» 
для всього діапазону дробових ваг, а не для однієї точки.

Додатково перевірено інваріанти (а) і (в). Контрприкладів hypothesis не знайшов.

Вивід pytest:
```
tests/test_fee_calculator.py::test_fee_below_limit PASSED                [ 16%]
tests/test_fee_calculator.py::test_fee_above_limit PASSED                [ 33%]
tests/test_fee_calculator.py::test_fee_at_limit_is_free PASSED           [ 50%]
tests/test_fee_calculator.py::test_any_weight_up_to_limit_is_free PASSED [ 66%]
tests/test_fee_calculator.py::test_fee_is_never_negative PASSED          [ 83%]
tests/test_fee_calculator.py::test_fee_is_monotonic_in_weight PASSED     [100%]

============================== 6 passed in 2.38s ==============================
```

## 4. Мутаційне тестування

| № | Мутація                                | Початковий прогін | Після дописаного тесту |
|---|---|---|---|
| 1 | `FREE_WEIGHT_LIMIT_KG = 23 → 24`       | вижив | вбитий |
| 2 | `FREE_WEIGHT_LIMIT_KG = 23 → None`     | вбитий | вбитий |
| 3 | `EXCESS_BAGGAGE_FEE = 1500.0 → 1501.0` | вбитий | вбитий |
| 4 | `EXCESS_BAGGAGE_FEE = 1500.0 → None`   | вбитий | вбитий |
| 5 | Зміна знаків: `<=` на `<`              | вбитий | вбитий |
| 6 | `return 0.0 → return 1.0`              | вбитий | вбитий |

| Прогін | Мутантів | Вбито | Вижило | Mutation score |
|---|---|---|---|---|
| Початковий (2 старі + RED + 3 property-based) | 6 | 5 | 1 | 83.3% |
| Після дописаного тесту | 6 | 6 | 0 | 100% |

Вивід mutmut, початковий прогін:

```
> 1
6/6  🎉 5  ⏰ 0  🤔 0  🙁 1  🔇 0

> python -m mutmut results
Survived 🙁 (1)

---- baggage/fee_calculator.py (1) ----

1

> python -m mutmut show 1
-    FREE_WEIGHT_LIMIT_KG = 23
+    FREE_WEIGHT_LIMIT_KG = 24
```

Мутант №1 зсуває межу з 23 на 24 кг. Він вижив, бо жоден тест не перевіряв вагу між 23 і 24 кг. 
Дописано тест, що вбиває мутант:

```
def test_fee_just_above_limit_is_charged():
    calc = BaggageFeeCalculator()
    assert calc.calculate(23.1) == 1500
    assert calc.calculate(24) == 1500
```

Вивід mutmut після дописаного тесту:

```
> python -m mutmut run
6/6  🎉 6  ⏰ 0  🤔 0  🙁 0  🔇 0

> python -m mutmut results
(список Survived порожній: усі 6 мутантів вбито)
```

Виводи mutmut: [`docs/mutmut_initial.txt`](docs/mutmut_initial.txt), [`docs/mutmut_final.txt`](docs/mutmut_final.txt).

## AI Usage

| Інструмент ШІ | Список промптів або опис задачі, делегованої ШІ |
|---|---|
| Claude Code | 1. Реалізація завдань 1–4<br>2. Делеговано ШІ задачу по оформленню звіту за прикладом попереднього завдання. |
