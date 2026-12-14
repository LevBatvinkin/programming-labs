```python
def evaluate_motor_speed(rpm_list, nominal=1500, tolerance=0.05):
    if not rpm_list:
        return 0.0
    low, high = nominal * (1 - tolerance), nominal * (1 + tolerance)
    good = sum(1 for rpm in rpm_list if low <= rpm <= high)
    return good / len(rpm_list) * 100


if __name__ == '__main__':
    test1 = [1480, 1495, 1500, 1520, 1550, 1450, 1510, 1490]
    test2 = [1300, 1600, 1400, 1650, 1350, 1550]
    print(f"Тест 1: {evaluate_motor_speed(test1):.1f}%")
    print(f"Тест 2: {evaluate_motor_speed(test2):.1f}%")
```
