import json
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

class ExpenseTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker - Личные расходы")
        self.root.geometry("900x600")
        
        # Данные: список всех расходов
        self.expenses = []          # каждый элемент: dict с ключами id, amount, category, date
        self.max_id = 0
        
        # Файл по умолчанию для автосохранения
        self.default_file = "expenses.json"
        
        # Категории расходов
        self.categories = ["Еда", "Транспорт", "Развлечения", "Коммунальные услуги", "Здоровье", "Одежда", "Другое"]
        
        # Создание интерфейса
        self.create_widgets()
        
        # Загрузка данных из файла по умолчанию
        self.load_from_file(self.default_file)
        self.refresh_display()
    
    def create_widgets(self):
        # --- Панель ввода нового расхода ---
        input_frame = ttk.LabelFrame(self.root, text="Добавить расход", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)
        
        # Сумма
        ttk.Label(input_frame, text="Сумма (руб):", font=("Arial", 10)).grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.amount_var = tk.StringVar()
        self.amount_entry = ttk.Entry(input_frame, textvariable=self.amount_var, width=15, font=("Arial", 10))
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # Категория
        ttk.Label(input_frame, text="Категория:", font=("Arial", 10)).grid(row=0, column=2, sticky="e", padx=5, pady=5)
        self.category_var = tk.StringVar()
        self.category_combobox = ttk.Combobox(input_frame, textvariable=self.category_var, values=self.categories, width=15, font=("Arial", 10))
        self.category_combobox.grid(row=0, column=3, padx=5, pady=5)
        self.category_combobox.set("Еда")
        
        # Дата
        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):", font=("Arial", 10)).grid(row=0, column=4, sticky="e", padx=5, pady=5)
        self.date_var = tk.StringVar()
        self.date_entry = ttk.Entry(input_frame, textvariable=self.date_var, width=15, font=("Arial", 10))
        self.date_entry.grid(row=0, column=5, padx=5, pady=5)
        
        # Кнопка добавления
        self.add_btn = ttk.Button(input_frame, text="Добавить расход", command=self.add_expense, width=15)
        self.add_btn.grid(row=0, column=6, padx=10, pady=5)
        
        # --- Панель фильтрации и подсчёта ---
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация и подсчёт суммы за период", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)
        
        # Фильтр по категории
        ttk.Label(filter_frame, text="Фильтр по категории:", font=("Arial", 10)).grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.filter_category_var = tk.StringVar()
        self.filter_category_combobox = ttk.Combobox(filter_frame, textvariable=self.filter_category_var, values=["Все"] + self.categories, width=15, font=("Arial", 10))
        self.filter_category_combobox.grid(row=0, column=1, padx=5, pady=5)
        self.filter_category_combobox.set("Все")
        self.filter_category_combobox.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())
        
        # Фильтр по дате (диапазон)
        ttk.Label(filter_frame, text="Дата с (ГГГГ-ММ-ДД):", font=("Arial", 10)).grid(row=0, column=2, sticky="e", padx=5, pady=5)
        self.filter_date_from_var = tk.StringVar()
        self.filter_date_from_entry = ttk.Entry(filter_frame, textvariable=self.filter_date_from_var, width=12, font=("Arial", 10))
        self.filter_date_from_entry.grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Label(filter_frame, text="по (ГГГГ-ММ-ДД):", font=("Arial", 10)).grid(row=0, column=4, sticky="e", padx=5, pady=5)
        self.filter_date_to_var = tk.StringVar()
        self.filter_date_to_entry = ttk.Entry(filter_frame, textvariable=self.filter_date_to_var, width=12, font=("Arial", 10))
        self.filter_date_to_entry.grid(row=0, column=5, padx=5, pady=5)
        
        self.apply_filter_btn = ttk.Button(filter_frame, text="Применить фильтры", command=self.apply_filters, width=15)
        self.apply_filter_btn.grid(row=0, column=6, padx=5, pady=5)
        
        self.reset_filters_btn = ttk.Button(filter_frame, text="Сбросить фильтры", command=self.reset_filters, width=15)
        self.reset_filters_btn.grid(row=0, column=7, padx=5, pady=5)
        
        # Результат подсчёта
        self.sum_label = ttk.Label(filter_frame, text="Общая сумма за период: 0.00 руб", font=("Arial", 11, "bold"), foreground="green")
        self.sum_label.grid(row=1, column=0, columnspan=8, pady=10)
        
        # --- Таблица для отображения расходов ---
        tree_frame = ttk.Frame(self.root)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Прокрутка
        scrollbar_y = ttk.Scrollbar(tree_frame)
        scrollbar_y.pack(side="right", fill="y")
        scrollbar_x = ttk.Scrollbar(tree_frame, orient="horizontal")
        scrollbar_x.pack(side="bottom", fill="x")
        
        # Колонки
        columns = ("id", "amount", "category", "date")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings",
                                  yscrollcommand=scrollbar_y.set,
                                  xscrollcommand=scrollbar_x.set)
        scrollbar_y.config(command=self.tree.yview)
        scrollbar_x.config(command=self.tree.xview)
        
        # Заголовки
        self.tree.heading("id", text="ID")
        self.tree.heading("amount", text="Сумма (руб)")
        self.tree.heading("category", text="Категория")
        self.tree.heading("date", text="Дата")
        
        # Ширина колонок
        self.tree.column("id", width=0, stretch=False)
        self.tree.column("amount", width=120)
        self.tree.column("category", width=150)
        self.tree.column("date", width=120)
        
        self.tree.pack(fill="both", expand=True)
        
        # --- Нижняя панель ---
        control_frame = ttk.Frame(self.root)
        control_frame.pack(fill="x", padx=10, pady=10)
        
        self.save_btn = ttk.Button(control_frame, text="Сохранить в JSON", command=self.save_to_file_dialog, width=15)
        self.save_btn.pack(side="left", padx=5)
        
        self.load_btn = ttk.Button(control_frame, text="Загрузить из JSON", command=self.load_from_file_dialog, width=15)
        self.load_btn.pack(side="left", padx=5)
        
        self.delete_btn = ttk.Button(control_frame, text="Удалить выбранный расход", command=self.delete_expense, width=20)
        self.delete_btn.pack(side="right", padx=5)
        
        # Статистика общая
        self.total_label = ttk.Label(control_frame, text="", font=("Arial", 9))
        self.total_label.pack(side="right", padx=10)
    
    # ---------- Работа с записями ----------
    def add_expense(self):
        """Добавление нового расхода с проверкой"""
        amount_str = self.amount_var.get().strip()
        category = self.category_var.get().strip()
        date_str = self.date_var.get().strip()
        
        # Проверка суммы
        try:
            amount = float(amount_str)
            if amount <= 0:
                messagebox.showerror("Ошибка", "Сумма должна быть положительным числом")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Сумма должна быть числом")
            return
        
        # Проверка даты
        if not self.is_valid_date(date_str):
            messagebox.showerror("Ошибка", "Неверный формат даты.\nИспользуйте ГГГГ-ММ-ДД\nПример: 2024-12-25")
            return
        
        # Генерация ID
        self.max_id += 1
        new_id = self.max_id
        
        # Создание записи
        expense = {
            "id": new_id,
            "amount": amount,
            "category": category,
            "date": date_str
        }
        self.expenses.append(expense)
        
        # Автосохранение
        self.save_to_file(self.default_file)
        
        # Очистка полей
        self.amount_var.set("")
        self.date_var.set("")
        # Категория остаётся выбранной
        
        # Обновление отображения
        self.refresh_display()
        messagebox.showinfo("Успех", f"Добавлен расход:\n{category}: {amount:.2f} руб от {date_str}")
    
    def delete_expense(self):
        """Удаление выбранной записи"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите запись для удаления")
            return
        
        item = self.tree.item(selected[0])
        record_id = item["values"][0]
        
        for i, exp in enumerate(self.expenses):
            if exp["id"] == record_id:
                confirm = messagebox.askyesno("Подтверждение",
                                             f"Удалить расход?\n{exp['category']}: {exp['amount']:.2f} руб от {exp['date']}")
                if confirm:
                    del self.expenses[i]
                break
        
        self.save_to_file(self.default_file)
        self.refresh_display()
    
    # ---------- Фильтрация, подсчёт и отображение ----------
    def apply_filters(self):
        """Применяет фильтры и обновляет таблицу, также считает сумму за период"""
        category_filter = self.filter_category_var.get().strip()
        date_from = self.filter_date_from_var.get().strip()
        date_to = self.filter_date_to_var.get().strip()
        
        # Проверка дат фильтра
        if date_from and not self.is_valid_date(date_from):
            messagebox.showerror("Ошибка", "Неверный формат даты 'с'")
            return
        if date_to and not self.is_valid_date(date_to):
            messagebox.showerror("Ошибка", "Неверный формат даты 'по'")
            return
        
        # Очистка таблицы
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        filtered_expenses = []
        total_sum = 0.0
        
        for exp in self.expenses:
            # Фильтр по категории
            if category_filter != "Все" and exp["category"] != category_filter:
                continue
            
            # Фильтр по диапазону дат
            exp_date = exp["date"]
            if date_from and exp_date < date_from:
                continue
            if date_to and exp_date > date_to:
                continue
            
            filtered_expenses.append(exp)
            total_sum += exp["amount"]
            
            # Вставка строки
            self.tree.insert("", "end", values=(
                exp["id"],
                f"{exp['amount']:.2f}",
                exp["category"],
                exp["date"]
            ))
        
        # Обновление суммы за период
        self.sum_label.config(text=f"Общая сумма за выбранный период: {total_sum:.2f} руб")
        
        # Обновление общей статистики
        self.update_total_statistics()
    
    def reset_filters(self):
        """Сброс всех фильтров"""
        self.filter_category_var.set("Все")
        self.filter_date_from_var.set("")
        self.filter_date_to_var.set("")
        self.apply_filters()
    
    def refresh_display(self):
        """Обновление отображения с учётом текущих фильтров"""
        self.apply_filters()
    
    def update_total_statistics(self):
        """Обновление общей статистики по всем расходам (без фильтров)"""
        total_all = sum(exp["amount"] for exp in self.expenses)
        count_all = len(self.expenses)
        self.total_label.config(text=f"Всего расходов: {count_all} | Общая сумма: {total_all:.2f} руб")
    
    # ---------- Работа с JSON ----------
    def save_to_file(self, filename):
        """Сохранение данных в JSON"""
        try:
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(self.expenses, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить файл:\n{e}")
            return False
    
    def load_from_file(self, filename):
        """Загрузка данных из JSON"""
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                self.expenses = data
                # Восстановление max_id
                if self.expenses:
                    self.max_id = max(exp.get("id", 0) for exp in self.expenses)
                else:
                    self.max_id = 0
                self.refresh_display()
                return True
            else:
                messagebox.showwarning("Предупреждение", "Файл не содержит список расходов")
                return False
        except FileNotFoundError:
            return False
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить файл:\n{e}")
            return False
    
    def save_to_file_dialog(self):
        """Диалог сохранения"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            if self.save_to_file(filename):
                messagebox.showinfo("Успех", f"Данные сохранены в {filename}")
    
    def load_from_file_dialog(self):
        """Диалог загрузки"""
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            if self.load_from_file(filename):
                self.save_to_file(self.default_file)  # синхронизация с файлом по умолчанию
                messagebox.showinfo("Успех", f"Данные загружены из {filename}")
    
    # ---------- Вспомогательные функции ----------
    @staticmethod
    def is_valid_date(date_str):
        """Проверка формата даты ГГГГ-ММ-ДД"""
        if not date_str:
            return False
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTrackerApp(root)
    root.mainloop()
