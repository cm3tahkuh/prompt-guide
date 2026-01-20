import sqlite3
from datetime import datetime

class TodoDatabase:
    def __init__(self, db_name='todo.db'):
        """Инициализация подключения к базе данных"""
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_table()
    
    def create_table(self):
        """Создаем таблицу задач, если её нет"""
        query = """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL,
            done INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        self.cursor.execute(query)
        self.conn.commit()
    
    def get_all_tasks(self):
        """Получить все задачи из базы"""
        self.cursor.execute("SELECT * FROM tasks ORDER BY created_at DESC")
        return self.cursor.fetchall()
    
    def add_task(self, task_text):
        """Добавить новую задачу"""
        query = "INSERT INTO tasks (task) VALUES (?)"
        self.cursor.execute(query, (task_text,))
        self.conn.commit()
        return self.cursor.lastrowid
    
    def delete_task(self, task_id):
        """Удалить задачу по ID"""
        query = "DELETE FROM tasks WHERE id = ?"
        self.cursor.execute(query, (task_id,))
        self.conn.commit()
        return self.cursor.rowcount > 0
    
    def toggle_task(self, task_id):
        """Переключить статус выполнения задачи"""
        # Сначала получаем текущий статус
        self.cursor.execute("SELECT done FROM tasks WHERE id = ?", (task_id,))
        result = self.cursor.fetchone()
        
        if result:
            new_status = 0 if result[0] == 1 else 1
            query = "UPDATE tasks SET done = ? WHERE id = ?"
            self.cursor.execute(query, (new_status, task_id))
            self.conn.commit()
            return True
        return False
    
    def update_task_text(self, task_id, new_text):
        """Обновить текст задачи"""
        query = "UPDATE tasks SET task = ? WHERE id = ?"
        self.cursor.execute(query, (new_text, task_id))
        self.conn.commit()
        return self.cursor.rowcount > 0
    
    def get_task(self, task_id):
        """Получить задачу по ID"""
        self.cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        return self.cursor.fetchone()
    
    def close(self):
        """Закрыть соединение с базой"""
        self.conn.close()

# Тестируем
if __name__ == "__main__":
    db = TodoDatabase()
    
    # Тестовые данные
    db.add_task("Протестировать приложение")
    db.add_task("Сделать кофе")
    
    tasks = db.get_all_tasks()
    print("✅ Все задачи в базе:")
    for task in tasks:
        print(f"ID: {task[0]}, Задача: {task[1]}, Выполнено: {task[2]}, Дата: {task[3]}")
    
    db.close()