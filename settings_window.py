from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QLabel, QFrame, QFileDialog, QMessageBox)
from PySide6.QtCore import Qt, QDate
import qtawesome as qta

class SettingsWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Баптаулар")
        self.setFixedSize(400, 300)
        self.setStyleSheet("background-color: #F0F2F5; font-family: 'Segoe UI';")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Тақырып
        title = QLabel("Жүйелік баптаулар")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #374151;")
        layout.addWidget(title)

        # --- Дерекқор бөлімі ---
        db_frame = QFrame()
        db_frame.setStyleSheet("background-color: white; border-radius: 8px; border: 1px solid #E5E7EB;")
        db_layout = QVBoxLayout(db_frame)
        
        db_label = QLabel("Дерекқорды басқару")
        db_label.setStyleSheet("font-weight: bold; color: #4B5563; border: none;")
        db_layout.addWidget(db_label)

        # Сақтық көшірме батырмасы
        self.btn_backup = QPushButton(" Сақтық көшірме жасау (Backup)")
        self.btn_backup.setIcon(qta.icon("fa5s.database", color="white"))
        self.btn_backup.setFixedHeight(40)
        self.btn_backup.setCursor(Qt.PointingHandCursor)
        self.btn_backup.setStyleSheet("""
            QPushButton {
                background-color: #2563EB;
                color: white;
                border-radius: 6px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover { background-color: #1D4ED8; }
        """)
        self.btn_backup.clicked.connect(self.run_backup)
        db_layout.addWidget(self.btn_backup)
        
        layout.addWidget(db_frame)
        layout.addStretch()

        # Жабу батырмасы
        btn_close = QPushButton("Жабу")
        btn_close.clicked.connect(self.close)
        btn_close.setStyleSheet("height: 35px; background: #9CA3AF; color: white; border-radius: 4px; border: none;")
        layout.addWidget(btn_close)

    # settings_window.py ішіндегі бэкап батырмасының функциясы:
    def run_backup(self):
        from PySide6.QtWidgets import QFileDialog, QMessageBox
        from PySide6.QtCore import QDate

        # 1. Файл сақталатын жерді сұраймыз
        default_name = f"marketflow_backup_{QDate.currentDate().toString('yyyyMMdd')}.sql"
        save_path, _ = QFileDialog.getSaveFileName(self, "Көшірмені сақтау", default_name, "SQL Files (*.sql)")

        if save_path:
            # 2. Database класындағы біз жаңағы жазған функцияны шақырамыз
            success, message = self.db.create_backup(save_path)
            
            if success:
                QMessageBox.information(self, "Сәтті", f"Дерекқор көшірмесі сақталды!")
            else:
                QMessageBox.critical(self, "Қате", f"Көшірме жасау кезінде қате шықты:\n{message}")