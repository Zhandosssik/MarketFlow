import sys
from PySide6.QtWidgets import QApplication, QMessageBox
from database import Database  # Импортируем ваше главное меню
from FirstWindow import FirstWindow

# Настройка для корректного отображения иконок на Windows
import os
basedir = os.path.dirname(__file__)

def main():
    # 1. Запуск Qt приложения
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # Современный стиль интерфейса

    # 2. Проверка подключения к Базе Данных
    try:
        db = Database()
        # Можно добавить проверку: если таблицы не созданы, создать их
        # db.create_tables() 
        print("Подключение к БД успешно.")
    except Exception as e:
        # Если база не работает — показываем ошибку и не запускаем программу
        error_msg = QMessageBox()
        error_msg.setIcon(QMessageBox.Critical)
        error_msg.setWindowTitle("Ошибка БД")
        error_msg.setText("Не удалось подключиться к базе данных PostgreSQL.")
        error_msg.setInformativeText(f"Детали: {e}\n\nПроверьте, запущен ли сервер PostgreSQL.")
        error_msg.exec()
        sys.exit(1)

    # 3. Запуск Главного Окна (Dashboard)
    window = FirstWindow()
    window.show()

    # 4. Бесконечный цикл приложения
    sys.exit(app.exec())

if __name__ == "__main__":
    main()