import sys
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QListWidget, QListWidgetItem, QCheckBox
import sqlite3

class TodoApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Список задач")
        self.resize(400, 300)

        self.conn = sqlite3.connect('tasks.db')
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                is_done INTEGER DEFAULT 0
            )
        ''')
        self.conn.commit()
        layout = QVBoxLayout()

        input_layout = QHBoxLayout()
        self.task_input = QLineEdit()
        input_layout.addWidget(self.task_input)
        add_button = QPushButton("Добавить")
        add_button.clicked.connect(self.add_task)
        input_layout.addWidget(add_button)
        layout.addLayout(input_layout)

        self.task_list = QListWidget()
        layout.addWidget(self.task_list)

        delete_button = QPushButton("Удалить выбранную")
        delete_button.clicked.connect(self.delete_task)
        layout.addWidget(delete_button)

        self.setLayout(layout)

        self.load_tasks()

    def load_tasks(self):
        self.task_list.clear()
        self.cursor.execute("SELECT id, title, is_done FROM tasks")
        tasks = self.cursor.fetchall()
        for task in tasks:
            item = QListWidgetItem()
            checkbox = QCheckBox(task[1])
            checkbox.setChecked(bool(task[2]))
            checkbox.stateChanged.connect(lambda state, tid=task[0]: self.update_task(tid, state))
            self.task_list.addItem(item)
            self.task_list.setItemWidget(item, checkbox)

    def add_task(self):
        title = self.task_input.text()
        if title:
            self.cursor.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
            self.conn.commit()
            self.task_input.clear()
            self.load_tasks()

    def update_task(self, task_id, state):
        is_done = 1 if state == 2 else 0
        self.cursor.execute("UPDATE tasks SET is_done = ? WHERE id = ?", (is_done, task_id))
        self.conn.commit()

    def delete_task(self):
        selected_items = self.task_list.selectedItems()
        if selected_items:
            item = selected_items[0]
            checkbox = self.task_list.itemWidget(item)
            title = checkbox.text()
            self.cursor.execute("DELETE FROM tasks WHERE title = ?", (title,))
            self.conn.commit()
            self.load_tasks()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TodoApp()
    window.show()
    sys.exit(app.exec())