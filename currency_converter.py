import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os

API_KEY = "YOUR_API_KEY"  # Замените на свой ключ
API_URL = f"https://v6.exchangerate-api.com/v6/{API_KEY}/latest/"
HISTORY_FILE = "history.json"

class CurrencyConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter")
        self.root.geometry("600x400")

        self.currencies = ["USD", "EUR", "RUB", "GBP", "JPY", "CNY", "CHF", "CAD", "AUD"]
        self.history = self.load_history()

        self.create_widgets()
        self.update_history_tree()

    def create_widgets(self):
        # Валюта "Из"
        tk.Label(self.root, text="Из:").grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.from_currency = tk.StringVar(value="USD")
        ttk.Combobox(self.root, textvariable=self.from_currency, values=self.currencies, width=5).grid(row=0, column=1, padx=5, pady=10)

        # Валюта "В"
        tk.Label(self.root, text="В:").grid(row=0, column=2, padx=10, pady=10, sticky="e")
        self.to_currency = tk.StringVar(value="RUB")
        ttk.Combobox(self.root, textvariable=self.to_currency, values=self.currencies, width=5).grid(row=0, column=3, padx=5, pady=10)

        # Сумма
        tk.Label(self.root, text="Сумма:").grid(row=1, column=0, padx=10, pady=10, sticky="e")
        self.amount_entry = tk.Entry(self.root, width=20)
        self.amount_entry.grid(row=1, column=1, columnspan=3, padx=5, pady=10)

        # Кнопка конвертации
        tk.Button(self.root, text="Конвертировать", command=self.convert).grid(row=2, columnspan=4, pady=15)

        # Результат
        tk.Label(self.root, text="Результат:").grid(row=3, column=0, padx=10, sticky="e")
        self.result_label = tk.Label(self.root, text="", width=25)
        self.result_label.grid(row=3, column=1, columnspan=3)

        # История
        tk.Label(self.root, text="История:").grid(row=4, columnspan=4, pady=(20, 5))
        self.history_tree = ttk.Treeview(self.root, columns=("from", "to", "amount", "result"), show='headings')
        self.history_tree.heading("from", text="Из")
        self.history_tree.heading("to", text="В")
        self.history_tree.heading("amount", text="Сумма")
        self.history_tree.heading("result", text="Результат")
        self.history_tree.grid(row=5, columnspan=4, sticky="nsew", padx=10)

    def convert(self):
        amount_str = self.amount_entry.get().strip()
        
        if not amount_str:
            messagebox.showerror("Ошибка", "Введите сумму!")
            return

        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError("Сумма должна быть положительной")
        except ValueError:
            messagebox.showerror("Ошибка", "Сумма должна быть положительным числом!")
            return

        from_cur = self.from_currency.get()
        to_cur = self.to_currency.get()

        if from_cur == to_cur:
            result = amount
            rate = 1.0
            self.show_result(result)
            self.add_to_history(from_cur, to_cur, amount, result)
            return

        try:
            response = requests.get(f"{API_URL}{from_cur}")
            data = response.json()
            
            if data.get('result') != 'success':
                raise Exception(data.get('error-type', 'Неизвестная ошибка API'))
                
            rate = data['conversion_rates'].get(to_cur)
            if rate is None:
                raise Exception(f"Конвертация из {from_cur} в {to_cur} недоступна")
                
            result = round(amount * rate, 2)
            self.show_result(result)
            self.add_to_history(from_cur, to_cur, amount, result)
            
        except Exception as e:
            messagebox.showerror("Ошибка API", f"Не удалось получить курс: {e}")

    def show_result(self, result):
        self.result_label.config(text=f"{result:.2f} {self.to_currency.get()}")

    def add_to_history(self, from_cur, to_cur, amount, result):
        entry = {
            "from": from_cur,
            "to": to_cur,
            "amount": amount,
            "result": result,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        self.history.append(entry)
        
        # Сохраняем только последние 20 записей для экономии места
        if len(self.history) > 20:
            self.history.pop(0)
            
        self.save_history()
        self.update_history_tree()

    def update_history_tree(self):
        for i in self.history_tree.get_children():
            self.history_tree.delete(i)
            
        for entry in self.history:
            self.history_tree.insert("", "end", values=(entry["from"], entry["to"], f"{entry['amount']:.2f}", f"{entry['result']:.2f}"))

    def save_history(self):
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(self.history, f, ensure_ascii=False, indent=4)

    def load_history(self):
        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return []


if __name__ == "__main__":
    import datetime  # Импортируем здесь для избежания ошибок при первом запуске
    root = tk.Tk()
    app = CurrencyConverterApp(root)
    root.mainloop()
