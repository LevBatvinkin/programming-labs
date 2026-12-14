```python
"""
Лабораторная работа № 5
Тема: Объектно-ориентированное программирование в приложении с оконным интерфейсом.
Вариант 3: Датчики.

Приложение имитирует опрос датчиков расстояния и температуры,
показывает текущие, минимальные и максимальные значения,
а также строит график последних 50 измерений.
"""

import random
import tkinter as tk
from tkinter import ttk, messagebox
from collections import deque


class Sensor:
    """Базовый класс датчика."""

    def __init__(self, name, min_range, max_range, unit):
        self.name = name
        self.min_range = float(min_range)
        self.max_range = float(max_range)
        self.unit = unit
        self._value = None
        self._minimum = None
        self._maximum = None
        self.history = deque(maxlen=50)

    @property
    def value(self):
        """Текущее измеренное значение (только для чтения)."""
        return self._value

    @property
    def minimum(self):
        """Минимальное измеренное значение."""
        return self._minimum

    @property
    def maximum(self):
        """Максимальное измеренное значение."""
        return self._maximum

    def read(self):
        """Получение показания. Реализуется в классах-потомках."""
        raise NotImplementedError("Метод read() должен быть переопределён")

    def _save_reading(self, value):
        """Проверка и сохранение нового показания."""
        value = float(value)
        if not self.min_range <= value <= self.max_range:
            raise ValueError(
                f"Показание должно быть в диапазоне "
                f"{self.min_range}...{self.max_range} {self.unit}"
            )

        self._value = value
        self.history.append(value)
        self._minimum = value if self._minimum is None else min(self._minimum, value)
        self._maximum = value if self._maximum is None else max(self._maximum, value)
        return self._value

    def reset_statistics(self):
        """Сброс накопленной статистики."""
        self._value = None
        self._minimum = None
        self._maximum = None
        self.history.clear()

    def __str__(self):
        return f"{self.name} ({self.min_range}...{self.max_range} {self.unit})"


class DistanceSensor(Sensor):
    """Датчик расстояния с имитацией измерений в метрах."""

    def __init__(self, name="Датчик расстояния"):
        super().__init__(name, 0.0, 10.0, "м")

    def read(self):
        # Имитация расстояния до объекта.
        value = random.uniform(self.min_range, self.max_range)
        return self._save_reading(value)


class TemperatureSensor(Sensor):
    """Датчик температуры с имитацией измерений в градусах Цельсия."""

    def __init__(self, name="Датчик температуры"):
        super().__init__(name, -20.0, 100.0, "°C")

    def read(self):
        # Имитация температуры окружающей среды или оборудования.
        value = random.uniform(self.min_range, self.max_range)
        return self._save_reading(value)


class SensorApp(tk.Tk):
    """Главное окно приложения для опроса и отображения датчиков."""

    def __init__(self, sensors):
        super().__init__()
        self.title("Система мониторинга датчиков — вариант 3")
        self.geometry("900x610")
        self.minsize(820, 560)

        self.sensors = sensors
        self.selected_sensor = None
        self.current_text = tk.StringVar(value="Выберите датчик")
        self.minimum_text = tk.StringVar(value="—")
        self.maximum_text = tk.StringVar(value="—")
        self.status_text = tk.StringVar(value="Готово к работе")

        self._build_widgets()
        self._draw_graph()

    def _build_widgets(self):
        """Создание и размещение элементов интерфейса."""
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        left = ttk.LabelFrame(self, text="Список датчиков", padding=12)
        left.grid(row=0, column=0, sticky="ns", padx=10, pady=10)

        self.sensor_list = tk.Listbox(left, width=25, height=8, exportselection=False)
        self.sensor_list.pack(fill="x", pady=(0, 10))

        for sensor in self.sensors:
            self.sensor_list.insert(tk.END, str(sensor))

        self.sensor_list.bind("<<ListboxSelect>>", self._on_select)

        ttk.Button(left, text="Опрос", command=self._poll_sensor).pack(fill="x", pady=4)
        ttk.Button(left, text="Сброс статистики", command=self._reset_sensor).pack(
            fill="x", pady=4
        )

        ttk.Separator(left).pack(fill="x", pady=10)
        ttk.Label(left, text="Состояние:").pack(anchor="w")
        ttk.Label(
            left, textvariable=self.status_text, wraplength=190,
            foreground="#245b8f"
        ).pack(anchor="w", pady=4)

        right = ttk.Frame(self, padding=10)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(2, weight=1)

        info = ttk.LabelFrame(right, text="Показания датчика", padding=12)
        info.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        info.columnconfigure(1, weight=1)

        ttk.Label(info, text="Текущее значение:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        ttk.Label(info, textvariable=self.current_text, font=("Arial", 13, "bold")).grid(
            row=0, column=1, sticky="w", padx=5, pady=5
        )

        ttk.Label(info, text="Минимальное значение:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        ttk.Label(info, textvariable=self.minimum_text).grid(
            row=1, column=1, sticky="w", padx=5, pady=5
        )

        ttk.Label(info, text="Максимальное значение:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        ttk.Label(info, textvariable=self.maximum_text).grid(
            row=2, column=1, sticky="w", padx=5, pady=5
        )

        graph_frame = ttk.LabelFrame(right, text="График последних 50 измерений", padding=8)
        graph_frame.grid(row=2, column=0, sticky="nsew")
        graph_frame.columnconfigure(0, weight=1)
        graph_frame.rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(
            graph_frame, width=620, height=330, bg="white",
            highlightthickness=1, highlightbackground="#b8b8b8"
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")

        log_frame = ttk.LabelFrame(right, text="Журнал измерений", padding=6)
        log_frame.grid(row=3, column=0, sticky="ew", pady=(10, 0))
        self.log = tk.Text(log_frame, height=5, wrap="word", state="disabled")
        self.log.pack(fill="both", expand=True)

        self.sensor_list.selection_set(0)
        self._on_select()

    def _on_select(self, event=None):
        """Обработка выбора датчика из списка."""
        selection = self.sensor_list.curselection()
        if not selection:
            self.selected_sensor = None
            return

        self.selected_sensor = self.sensors[selection[0]]
        self._update_values()
        self._draw_graph()
        self.status_text.set(f"Выбран: {self.selected_sensor.name}")

    def _poll_sensor(self):
        """Опрос выбранного датчика и обновление интерфейса."""
        if self.selected_sensor is None:
            messagebox.showwarning("Внимание", "Сначала выберите датчик.")
            return

        try:
            value = self.selected_sensor.read()
            self._update_values()
            self._draw_graph()
            self._add_log(
                f"{self.selected_sensor.name}: {value:.2f} "
                f"{self.selected_sensor.unit}"
            )
            self.status_text.set("Опрос выполнен успешно")
        except (ValueError, TypeError, NotImplementedError) as error:
            messagebox.showerror("Ошибка опроса", str(error))
            self.status_text.set("Ошибка при опросе")

    def _update_values(self):
        """Обновление текстовых показателей."""
        sensor = self.selected_sensor
        if sensor is None or sensor.value is None:
            self.current_text.set("Нет данных")
            self.minimum_text.set("—")
            self.maximum_text.set("—")
            return

        unit = sensor.unit
        self.current_text.set(f"{sensor.value:.2f} {unit}")
        self.minimum_text.set(f"{sensor.minimum:.2f} {unit}")
        self.maximum_text.set(f"{sensor.maximum:.2f} {unit}")

    def _draw_graph(self):
        """Построение графика истории измерений на Canvas."""
        self.canvas.delete("all")
        width = max(self.canvas.winfo_width(), 620)
        height = max(self.canvas.winfo_height(), 330)

        left, right, top, bottom = 55, width - 20, 20, height - 40
        self.canvas.create_line(left, top, left, bottom, fill="#555")
        self.canvas.create_line(left, bottom, right, bottom, fill="#555")
        self.canvas.create_text(12, top, text="Значение", anchor="nw", fill="#444")
        self.canvas.create_text(right, bottom + 22, text="Номер измерения", anchor="se", fill="#444")

        sensor = self.selected_sensor
        if sensor is None or not sensor.history:
            self.canvas.create_text(
                (left + right) / 2, (top + bottom) / 2,
                text="Выполните опрос датчика, чтобы увидеть график",
                fill="#777"
            )
            return

        values = list(sensor.history)
        low = min(values)
        high = max(values)
        if high == low:
            padding = max(abs(high) * 0.05, 1.0)
            low -= padding
            high += padding

        self.canvas.create_text(left - 8, top, text=f"{high:.1f}", anchor="e", fill="#444")
        self.canvas.create_text(left - 8, bottom, text=f"{low:.1f}", anchor="e", fill="#444")

        # Горизонтальная сетка.
        for i in range(1, 5):
            y = top + (bottom - top) * i / 5
            self.canvas.create_line(left, y, right, y, fill="#e5e5e5", dash=(2, 3))

        points = []
        for index, value in enumerate(values):
            x = left if len(values) == 1 else left + index * (right - left) / (len(values) - 1)
            y = bottom - (value - low) * (bottom - top) / (high - low)
            points.extend((x, y))

        if len(values) > 1:
            self.canvas.create_line(*points, fill="#1769aa", width=2, smooth=True)

        for index in range(0, len(points), 2):
            x, y = points[index], points[index + 1]
            self.canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill="#e87522", outline="")

        self.canvas.create_text(
            right, top + 8,
            text=f"Измерений: {len(values)}",
            anchor="ne", fill="#444"
        )

    def _reset_sensor(self):
        """Сброс истории и статистики выбранного датчика."""
        if self.selected_sensor is None:
            messagebox.showwarning("Внимание", "Сначала выберите датчик.")
            return

        self.selected_sensor.reset_statistics()
        self._update_values()
        self._draw_graph()
        self._add_log(f"Статистика датчика «{self.selected_sensor.name}» сброшена")
        self.status_text.set("Статистика сброшена")

    def _add_log(self, message):
        """Добавление сообщения в журнал."""
        self.log.configure(state="normal")
        self.log.insert(tk.END, message + "\n")
        self.log.see(tk.END)
        self.log.configure(state="disabled")


def main():
    """Создание датчиков и запуск приложения."""
    sensors = [
        DistanceSensor(),
        TemperatureSensor()
    ]
    app = SensorApp(sensors)
    app.mainloop()


if __name__ == "__main__":
    main()
```
