from PySide6.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QLineEdit, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QPushButton, QMessageBox, QAbstractItemView, QFrame)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QFont, QColor

class DeletedItemsWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Жойылған тауарлар")
        self.resize(1100, 600)
        self.db = db
        
        self.setStyleSheet("""
            QDialog { background-color: #F5F6FA; }
            QLabel { color: black; font-size: 14px; }
            QLineEdit { 
                background-color: white; 
                color: black; 
                border: 1px solid #ccc; 
                border-radius: 4px; 
                padding: 6px;
            }
            QPushButton {
                font-size: 13px;
                font-weight: bold;
                border-radius: 4px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        toolbar = QHBoxLayout()
        
        self.btn_restore = QPushButton(" Қалпына келтіру")
        self.btn_restore.setFixedSize(160, 35)
        self.btn_restore.setCursor(Qt.PointingHandCursor)
        self.btn_restore.clicked.connect(self.restore_item)
        self.btn_restore.setStyleSheet("""
            QPushButton { 
                background-color: white; 
                color: #2E7D32; 
                border: 1px solid #2E7D32; 
            }
            QPushButton:hover { background-color: #E8F5E9; }
        """)
        toolbar.addWidget(self.btn_restore)

        self.btn_del_perm = QPushButton(" Түпкілікті жою")
        self.btn_del_perm.setFixedSize(150, 35)
        self.btn_del_perm.setCursor(Qt.PointingHandCursor)
        self.btn_del_perm.clicked.connect(self.delete_permanently)
        self.btn_del_perm.setStyleSheet("""
            QPushButton { 
                background-color: white; 
                color: #D32F2F; 
                border: 1px solid #D32F2F; 
            }
            QPushButton:hover { background-color: #FFEBEE; }
        """)
        toolbar.addWidget(self.btn_del_perm)

        self.btn_clear = QPushButton(" Барлығын тазалау")
        self.btn_clear.setFixedSize(150, 35)
        self.btn_clear.setCursor(Qt.PointingHandCursor)
        self.btn_clear.clicked.connect(self.clear_all)
        self.btn_clear.setStyleSheet("""
            QPushButton { 
                background-color: white; 
                color: #B71C1C; 
                border: 1px solid #B71C1C; 
            }
            QPushButton:hover { background-color: #FFEBEE; }
        """)
        toolbar.addWidget(self.btn_clear)

        toolbar.addStretch()

        search_icon = QLabel("🔍")
        search_icon.setStyleSheet("color: #777; font-size: 16px;")
        toolbar.addWidget(search_icon)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Атауы, штрих-код бойынша іздеу...")
        self.search_input.setFixedWidth(250)
        self.search_input.textChanged.connect(self.filter_table)
        toolbar.addWidget(self.search_input)

        self.btn_refresh = QPushButton(" Жаңарту")
        self.btn_refresh.setFixedSize(100, 35)
        self.btn_refresh.setCursor(Qt.PointingHandCursor)
        self.btn_refresh.clicked.connect(self.load_data)
        self.btn_refresh.setStyleSheet("""
            QPushButton { 
                background-color: white; 
                color: #1976D2; 
                border: 1px solid #1976D2; 
            }
            QPushButton:hover { background-color: #E3F2FD; }
        """)
        toolbar.addWidget(self.btn_refresh)
        
        layout.addLayout(toolbar)

        self.table = QTableWidget()
        columns = ["Атауы", "Штрих-код", "Себебі (Санаты)", "Саны", "Бағасы (тг)", "Жою күні"]
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch) 
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch) 
        
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        
        self.table.setStyleSheet("""
            QTableWidget { 
                background-color: white; 
                color: black; 
                border: 1px solid #ccc; 
                font-size: 14px;
            }
            QHeaderView::section { 
                background-color: #EFEFEF; 
                color: black; 
                font-weight: bold; 
                border: none; 
                padding: 8px; 
                border-bottom: 2px solid #ccc;
            }
            QTableWidget::item { 
                padding: 5px; 
                color: black; 
                border-bottom: 1px solid #f0f0f0;
            }
            QTableWidget::item:selected { 
                background-color: #E3F2FD; 
                color: black; 
            }
        """)
        layout.addWidget(self.table)

        footer = QHBoxLayout()
        self.status_lbl = QLabel("Барлық жойылған тауарлар: 0")
        footer.addWidget(self.status_lbl)
        
        footer.addStretch()
        
        btn_close = QPushButton("Жабу")
        btn_close.setFixedSize(120, 35)
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.clicked.connect(self.close)
        btn_close.setStyleSheet("""
            QPushButton { 
                background-color: #607D8B; 
                color: white; 
                border: none;
            }
            QPushButton:hover { background-color: #546E7A; }
        """)
        footer.addWidget(btn_close)
        
        layout.addLayout(footer)

        self.load_data()

    def load_data(self):
        self.table.setRowCount(0)
        self.items_data = self.db.get_all_writeoffs()
        self.populate_table(self.items_data)

    def populate_table(self, data):
        self.table.setRowCount(len(data))
        for row, item in enumerate(data):
            
            name_item = QTableWidgetItem(str(item[1]))
            name_item.setData(Qt.UserRole, {"writeoff_id": item[0], "item_id": item[7], "qty": item[6]})
            self.table.setItem(row, 0, name_item)
            
            self.table.setItem(row, 1, QTableWidgetItem(str(item[2] if item[2] else "")))
            
            self.table.setItem(row, 2, QTableWidgetItem(str(item[3])))

            qty_item = QTableWidgetItem(str(item[6]))
            qty_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 3, qty_item)
            
            price_val = f"{item[4]:.2f}" if item[4] else "0.00"
            self.table.setItem(row, 4, QTableWidgetItem(price_val))
            
            date_val = str(item[5]) if item[5] else ""
            self.table.setItem(row, 5, QTableWidgetItem(date_val))
            
        self.status_lbl.setText(f"Барлық жойылған тауарлар: {len(data)}")

    def restore_item(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Назар аударыңыз", "Қалпына келтіру үшін тауарды таңдаңыз")
            return
            
        data = self.table.item(row, 0).data(Qt.UserRole)
        
        qty_to_restore = data['qty']
        
        if qty_to_restore <= 0:
            QMessageBox.warning(self, "Қате", 
                                "Бұл жазбаны қалпына келтіру мүмкін емес.\n"
                                "Бұл бағдарлама жаңартылғанға дейін жасалған ескі есептен шығару.\n"
                                "Онда тауар ID-і және нақты саны сақталмаған.")
            return
        
        msg = QMessageBox(self)
        msg.setWindowTitle("Қалпына келтіру")
        msg.setText(f"Бұл тауарды қоймаға қайтару ({qty_to_restore} дана)?")
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg.setStyleSheet("QLabel{color: black;} QPushButton{color: black; background-color: white; border: 1px solid gray;}")
        
        if msg.exec() == QMessageBox.Yes:
            if self.db.restore_item(data['writeoff_id'], data['item_id'], qty_to_restore):
                QMessageBox.information(self, "Сәтті", "Тауар қоймаға қалпына келтірілді!")
                self.load_data()

    def delete_permanently(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Назар аударыңыз", "Жою үшін қатарды таңдаңыз")
            return
            
        data = self.table.item(row, 0).data(Qt.UserRole)
        
        msg = QMessageBox(self)
        msg.setWindowTitle("Жою")
        msg.setText("Тарихтан жазбаны түпкілікті жою керек пе?\n(Тауар қоймаға ҚАЙТАРЫЛМАЙДЫ)")
        msg.setIcon(QMessageBox.Warning)
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg.setStyleSheet("QLabel{color: black;} QPushButton{color: black; background-color: white; border: 1px solid gray;}")
        
        if msg.exec() == QMessageBox.Yes:
            self.db.delete_writeoff_permanently(data['writeoff_id'])
            self.load_data()

    def clear_all(self):
        if not self.items_data:
            return

        msg = QMessageBox(self)
        msg.setWindowTitle("Тазалау")
        msg.setText("Жойылған тауарлардың БАРЛЫҚ тарихын тазалауға сенімдісіз бе?\nБұл әрекетті болдырмау мүмкін емес.")
        msg.setIcon(QMessageBox.Critical)
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg.setStyleSheet("QLabel{color: black;} QPushButton{color: black; background-color: white; border: 1px solid gray;}")
        
        if msg.exec() == QMessageBox.Yes:
            self.db.clear_all_writeoffs()
            self.load_data()

    def filter_table(self, text):
        text = text.lower()
        if hasattr(self, 'items_data'):
            filtered = []
            for item in self.items_data:
                if text in str(item[1]).lower() or text in str(item[2]).lower():
                    filtered.append(item)
            self.populate_table(filtered)