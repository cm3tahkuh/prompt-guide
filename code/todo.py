from database import TodoDatabase

class TodoApp:
    def __init__(self):
        """Инициализация приложения"""
        self.db = TodoDatabase()
    
    def load_tasks(self):
        """Загрузить все задачи из базы"""
        return self.db.get_all_tasks()
    
    def add_new_task(self, task_text):
        """Добавить новую задачу"""
        if task_text.strip():
            return self.db.add_task(task_text.strip())
        return None
    
    def delete_task(self, task_id):
        """Удалить задачу"""
        return self.db.delete_task(task_id)
    
    def toggle_task_status(self, task_id):
        """Переключить статус выполнения"""
        return self.db.toggle_task(task_id)
    
    def update_task(self, task_id, new_text):
        """Обновить текст задачи"""
        if new_text.strip():
            return self.db.update_task_text(task_id, new_text.strip())
        return False
    
    def close(self):
        """Закрыть соединение с базой"""
        self.db.close()

# Тестируем логику
if __name__ == "__main__":
    app = TodoApp()
    
    print("🧪 Тестируем логику приложения...")
    
    # Добавляем задачу
    task_id = app.add_new_task("Протестировать логику приложения")
    print(f"✅ Добавлена задача с ID: {task_id}")
    
    # Получаем все задачи
    tasks = app.load_tasks()
    print(f"📋 Всего задач: {len(tasks)}")
    
    app.close()