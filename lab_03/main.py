### Файл `variant3_main.py`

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

