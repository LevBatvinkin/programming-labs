### Файл `variant3_mod.py`

```python
"""Модуль для мониторинга трехфазной сети (Вариант 3)."""

def analyze_phases(phase_loads):
    """Вычисляет суммарные нагрузки по каждой фазе."""
    return {phase: sum(values) for phase, values in phase_loads.items()}

def detect_imbalance(phase_loads, max_diff=15.0):
    """Находит максимальное расхождение средних токов."""
    means = [sum(v) / len(v) if v else 0 for v in phase_loads.values()]
    diff = max(means) - min(means) if means else 0
    return diff > max_diff, round(diff, 2)

def get_last_n_samples(phase_loads, n=5):
    """Формирует словарь с n последними измерениями с помощью срезов."""
    return {phase: values[-n:] for phase, values in phase_loads.items()}

if __name__ == '__main__':
    # Автотест модуля
    test_loads = {'A': [10, 12], 'B': [11, 11], 'C': [10, 13]}
    print(analyze_phases(test_loads))
```

### Файл `variant3_main.py`

```python
import sys
from variant3_mod import analyze_phases, detect_imbalance, get_last_n_samples

# Чтение количества последних замеров из sys.argv (fallback = 3)
n = int(sys.argv[1]) if len(sys.argv) > 1 else 3

# Входные данные (часовые токовые нагрузки)
loads = {'A': [110, 115, 120, 118], 
         'B': [95, 98, 92, 96], 
         'C': [140, 145, 150, 148]}

# Вызов функций из модуля
total_sums = analyze_phases(loads)
is_unbalanced, max_diff = detect_imbalance(loads)
recent = get_last_n_samples(loads, n)

# Вывод результатов
print("=== МОНИТОРИНГ ТРЕХФАЗНОЙ СЕТИ ===")
print(f"Суммарные токи фаз: {total_sums}")
print(f"Перекос фаз: {'ДА' if is_unbalanced else 'НЕТ'} (макс. расхождение: {max_diff} А)")
print(f"Свежие замеры (срез [-{n}:]): {recent}")
```
