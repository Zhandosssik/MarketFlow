from PySide6.QtWidgets import (QDialog, QVBoxLayout, QLabel, QComboBox, 
                               QPushButton, QMessageBox, QListView)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

class SelectCashDeskDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Кассаны таңдау")
        self.resize(400, 250)
        self.db = db
        self.selected_desk_id = None
        self.selected_desk_name = None

        self.setStyleSheet("""
            QDialog { background-color: #F5F6FA; }
            QLabel { color: black; font-family: 'Segoe UI'; font-size: 16px; font-weight: bold; }
            
            QComboBox {
                background-color: white;
                color: black;
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                color: black;
                selection-background-color: #E0E7FF;
                selection-color: black;
                outline: none;
            }
            
            QPushButton {
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 12px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #1D4ED8; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)

        lbl = QLabel("Сауда нүктесін (Кассаны) таңдаңыз:")
        lbl.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl)

        self.combo_desks = QComboBox()
        self.combo_desks.setView(QListView()) 
        layout.addWidget(self.combo_desks)

        btn_select = QPushButton("Ауысымды ашу")
        btn_select.setCursor(Qt.PointingHandCursor)
        btn_select.clicked.connect(self.confirm_selection)
        layout.addWidget(btn_select)

        self.load_shops()

    def load_shops(self):
        self.combo_desks.clear()
        try:
            cursor = self.db.conn.cursor()
            cursor.execute("SELECT id, name FROM locations WHERE type = 'shop' ORDER BY id")
            shops = cursor.fetchall()

            if not shops:
                self.combo_desks.addItem("Қолжетімді кассалар жоқ", None)
                self.combo_desks.setEnabled(False)
            else:
                for s_id, s_name in shops:
                    self.combo_desks.addItem(s_name, s_id)
                    
        except Exception as e:
            print(f"Кассаларды жүктеу қатесі: {e}")
            self.combo_desks.addItem("Дерекқор қатесі", None)

    def confirm_selection(self):
        desk_id = self.combo_desks.currentData()
        if desk_id is None:
            QMessageBox.warning(self, "Қате", "Таңдау үшін қолжетімді кассалар жоқ!")
            return
            
        self.selected_desk_id = desk_id
        self.selected_desk_name = self.combo_desks.currentText()
        self.accept()