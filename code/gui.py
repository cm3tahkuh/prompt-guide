import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from todo import TodoApp

class TodoGUI:
    def __init__(self, root):
        """Инициализация главного окна"""
        self.root = root
        self.root.title("To-Do List App")
        self.root.geometry("600x500")
        
        # Инициализируем логику приложения
        self.app = TodoApp()
        
        # Словарь для хранения ID задач (ключ - item в Treeview, значение - ID в БД)
        self.task_ids = {}
        
        # Настраиваем стили
        self.setup_styles()
        
        # Создаем интерфейс
        self.create_widgets()
        
        # Загружаем задачи
        self.load_tasks()
        
        # Обработчик закрытия окна
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_styles(self):
        """Настройка стилей для виджетов"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Стиль для выполненных задач
        style.configure('Done.Treeview', foreground='gray')
        style.configure('Normal.Treeview', foreground='black')
    
    def create_widgets(self):
        """Создание всех элементов интерфейса"""
        
        # ===== Верхняя панель: добавление задач =====
        input_frame = ttk.Frame(self.root, padding="10")
        input_frame.pack(fill=tk.X)
        
        ttk.Label(input_frame, text="Новая задача:", font=('Arial', 11)).pack(side=tk.LEFT, padx=(0, 10))
        
        self.task_entry = ttk.Entry(input_frame, font=('Arial', 11), width=40)
        self.task_entry.pack(side=tk.LEFT, padx=(0, 10), fill=tk.X, expand=True)
        self.task_entry.bind('<Return>', lambda e: self.add_task())
        
        add_btn = ttk.Button(input_frame, text="➕ Добавить", 
                           command=self.add_task)
        add_btn.pack(side=tk.LEFT)
        
        # ===== Список задач =====
        list_frame = ttk.Frame(self.root, padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # Создаем Treeview с полосой прокрутки
        columns = ('status', 'task', 'date')
        self.tree = ttk.Treeview(list_frame, columns=columns, 
                                show='headings', height=15)
        
        # Настраиваем колонки
        self.tree.heading('status', text='✓', anchor=tk.CENTER)
        self.tree.heading('task', text='Задача')
        self.tree.heading('date', text='Дата создания')
        
        self.tree.column('status', width=50, anchor=tk.CENTER)
        self.tree.column('task', width=350)
        self.tree.column('date', width=150)
        
        # Полоса прокрутки
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Размещаем
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Привязываем события
        self.tree.bind('<Double-1>', self.on_task_double_click)
        self.tree.bind('<Button-1>', self.on_task_click)
        self.tree.bind('<Delete>', self.delete_selected_task)
        
        # ===== Панель управления =====
        control_frame = ttk.Frame(self.root, padding="10")
        control_frame.pack(fill=tk.X)
        
        # Кнопки управления
        ttk.Button(control_frame, text="✅ Выполнить", 
                  command=self.toggle_task_status).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(control_frame, text="✏️ Редактировать", 
                  command=self.edit_task).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(control_frame, text="🗑️ Удалить", 
                  command=self.delete_selected_task).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(control_frame, text="🔄 Обновить", 
                  command=self.load_tasks).pack(side=tk.LEFT, padx=5)
        
        # Статус бар
        self.status_var = tk.StringVar(value="Готово к работе")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, 
                              relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def load_tasks(self):
        """Загрузка задач из базы и отображение в Treeview"""
        # Очищаем текущий список и словарь
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.task_ids.clear()
        
        # Загружаем задачи
        tasks = self.app.load_tasks()
        
        # Добавляем в Treeview
        for task in tasks:
            task_id, task_text, done, created_at = task
            
            # Статус
            status = "✓" if done else "○"
            
            # Форматируем дату
            if created_at:
                # Оставляем только дату (без времени)
                date_parts = created_at.split()
                date_str = date_parts[0] if len(date_parts) > 0 else created_at
            else:
                date_str = ""
            
            # Добавляем в список
            item = self.tree.insert('', 'end', values=(status, task_text, date_str))
            
            # Сохраняем связь между item в Treeview и ID в БД
            self.task_ids[item] = task_id
            
            # Если задача выполнена, меняем цвет
            if done:
                self.tree.item(item, tags=('done',))
            else:
                self.tree.item(item, tags=('normal',))
        
        # Настраиваем теги для цветов
        self.tree.tag_configure('done', foreground='gray')
        self.tree.tag_configure('normal', foreground='black')
        
        # Обновляем статус
        self.status_var.set(f"Загружено задач: {len(tasks)}")
    
    def add_task(self):
        """Добавление новой задачи"""
        task_text = self.task_entry.get().strip()
        
        if not task_text:
            messagebox.showwarning("Пустая задача", "Введите текст задачи!")
            return
        
        # Добавляем в базу
        task_id = self.app.add_new_task(task_text)
        
        if task_id:
            # Очищаем поле ввода
            self.task_entry.delete(0, tk.END)
            
            # Перезагружаем список
            self.load_tasks()
            
            # Фокусируемся на поле ввода
            self.task_entry.focus()
            
            self.status_var.set(f"Задача добавлена (ID: {task_id})")
        else:
            messagebox.showerror("Ошибка", "Не удалось добавить задачу")
    
    def on_task_click(self, event):
        """Обработчик клика по задаче"""
        # Этот метод теперь не обязателен, но оставим для возможных будущих улучшений
        pass
    
    def on_task_double_click(self, event):
        """Обработчик двойного клика по задаче - редактирование"""
        item = self.tree.identify_row(event.y)
        if item and item in self.task_ids:
            task_id = self.task_ids[item]
            self.edit_task(task_id)
    
    def get_selected_task_id(self):
        """Получить ID выбранной задачи"""
        selected_items = self.tree.selection()
        if selected_items:
            item = selected_items[0]
            if item in self.task_ids:
                return self.task_ids[item]
        return None
    
    def get_selected_item(self):
        """Получить выбранный элемент Treeview"""
        selected_items = self.tree.selection()
        if selected_items:
            return selected_items[0]
        return None
    
    def toggle_task_status(self):
        """Изменить статус выполнения задачи"""
        task_id = self.get_selected_task_id()
        if not task_id:
            messagebox.showwarning("Выбор задачи", "Выберите задачу из списка!")
            return
        
        if self.app.toggle_task_status(task_id):
            self.load_tasks()
            self.status_var.set(f"Статус задачи #{task_id} изменен")
        else:
            messagebox.showerror("Ошибка", "Не удалось изменить статус задачи")
    
    def edit_task(self, task_id=None):
        """Редактирование текста задачи"""
        if not task_id:
            task_id = self.get_selected_task_id()
        
        if not task_id:
            messagebox.showwarning("Выбор задачи", "Выберите задачу для редактирования!")
            return
        
        # Получаем текущий текст задачи
        task_data = self.app.db.get_task(task_id)
        if not task_data:
            messagebox.showerror("Ошибка", "Задача не найдена!")
            return
        
        current_text = task_data[1]
        
        # Диалог редактирования
        new_text = simpledialog.askstring(
            "Редактирование задачи",
            "Введите новый текст задачи:",
            initialvalue=current_text,
            parent=self.root
        )
        
        if new_text and new_text != current_text:
            if self.app.update_task(task_id, new_text):
                self.load_tasks()
                self.status_var.set(f"Задача #{task_id} отредактирована")
            else:
                messagebox.showerror("Ошибка", "Не удалось обновить задачу")
    
    def delete_selected_task(self, event=None):
        """Удаление выбранной задачи"""
        task_id = self.get_selected_task_id()
        if not task_id:
            messagebox.showwarning("Выбор задачи", "Выберите задачу для удаления!")
            return
        
        # Подтверждение удаления
        if messagebox.askyesno("Подтверждение", 
                              "Вы уверены, что хотите удалить эту задачу?"):
            if self.app.delete_task(task_id):
                self.load_tasks()
                self.status_var.set(f"Задача #{task_id} удалена")
            else:
                messagebox.showerror("Ошибка", "Не удалось удалить задачу")
    
    def on_closing(self):
        """Обработчик закрытия окна"""
        self.app.close()
        self.root.destroy()

def main():
    """Запуск приложения"""
    root = tk.Tk()
    app = TodoGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()