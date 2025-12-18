from PySide6.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QLineEdit, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QPushButton, QMessageBox, QAbstractItemView, 
                               QComboBox, QListWidget)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QFont, QColor

class BanSelectionDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Тыйым салынғандарға қосу")
        self.resize(500, 450)
        self.db = db
        self.selected_item_id = None
        
        self.setStyleSheet("""
            QDialog { background-color: white; }
            
            QLabel { 
                color: black; 
                font-weight: bold; 
                font-size: 14px;
            }
            
            QLineEdit { 
                border: 1px solid #ccc; 
                border-radius: 4px; 
                padding: 6px; 
                color: black; 
                background: white;
                font-size: 14px;
            }
            
            QListWidget { 
                border: 1px solid #ccc; 
                color: black; 
                background: white; 
                font-size: 14px;
            }
            QListWidget::item { 
                color: black; 
                padding: 5px;
            }
            QListWidget::item:selected {
                background-color: #E0E0E0;
                color: black;
            }

            QComboBox { 
                border: 1px solid #ccc; 
                border-radius: 4px; 
                padding: 6px; 
                color: black; 
                background: white;
                font-size: 14px;
            }
            QComboBox QAbstractItemView {
                color: black;
                background-color: white;
                selection-background-color: #DDD;
                selection-color: black;
                border: 1px solid #ccc;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        layout.addWidget(QLabel("Тауарды таңдаңыз:"))
        self.search_inp = QLineEdit()
        self.search_inp.setPlaceholderText("Атауы бойынша іздеу...")
        self.search_inp.textChanged.connect(self.filter_list)
        layout.addWidget(self.search_inp)
        
        self.item_list = QListWidget()
        layout.addWidget(self.item_list)
        
        layout.addWidget(QLabel("Тыйым салу себебі:"))
        self.reason_combo = QComboBox()
        self.reason_combo.addItems(["Партия ақауы", "Өндірістен алынды", "Жеткізушінің тыйымы", "Санкциялар", "Басқа"])
        self.reason_combo.setEditable(True) 
        self.reason_combo.lineEdit().setStyleSheet("color: black; background: white;")
        layout.addWidget(self.reason_combo)
        
        layout.addStretch()

        btn_layout = QHBoxLayout()
        btn_save = QPushButton("Тыйым салу")
        btn_save.clicked.connect(self.accept_selection)
        btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.setStyleSheet("""
            QPushButton { background-color: #D32F2F; color: white; padding: 8px 15px; border-radius: 4px; font-weight: bold; font-size: 14px; }
            QPushButton:hover { background-color: #B71C1C; }
        """)
        
        btn_cancel = QPushButton("Болдырмау")
        btn_cancel.clicked.connect(self.reject)
        btn_cancel.setCursor(Qt.PointingHandCursor)
        btn_cancel.setStyleSheet("""
            QPushButton { background-color: #777; color: white; padding: 8px 15px; border-radius: 4px; font-weight: bold; font-size: 14px; }
            QPushButton:hover { background-color: #555; }
        """)
        
        btn_layout.addWidget(btn_save)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)
        
        self.load_items()

    def load_items(self):
        self.items_data = self.db.get_available_for_ban()
        self.populate_list(self.items_data)

    def populate_list(self, data):
        self.item_list.clear()
        for item in data:
            text = f"{item[1]} (Штрих: {item[2]})"
            list_item = QTableWidgetItem(text)
            self.item_list.addItem(text)
            self.item_list.item(self.item_list.count() - 1).setData(Qt.UserRole, item[0])

    def filter_list(self, text):
        text = text.lower()
        if hasattr(self, 'items_data'):
            filtered = [i for i in self.items_data if text in i[1].lower() or text in str(i[2])]
            self.populate_list(filtered)

    def accept_selection(self):
        cur_item = self.item_list.currentItem()
        if not cur_item:
            QMessageBox.warning(self, "Қате", "Тізімнен тауарды таңдаңыз")
            return
        
        self.selected_item_id = cur_item.data(Qt.UserRole)
        self.reason = self.reason_combo.currentText()
        self.accept()


class BannedGoodsWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Тапсырыс беруге/жеткізуге тыйым салынған тауарлар")
        self.resize(1100, 600)
        self.db = db
        
        self.setStyleSheet("""
            QDialog { background-color: #F5F6FA; }
            
            QLabel { 
                color: black; 
                font-size: 14px; 
            }
            
            QLineEdit { 
                background-color: white; 
                color: black; 
                border: 1px solid #ccc; 
                border-radius: 4px; 
                padding: 6px;
                font-size: 14px;
            }
            
            QTableWidget { 
                background-color: white; 
                color: black; 
                border: 1px solid #ccc; 
                font-size: 14px;
                gridline-color: #E0E0E0;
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
                color: black;
                padding: 5px;
                border-bottom: 1px solid #f0f0f0;
            }
            QTableWidget::item:selected {
                background-color: #E3F2FD;
                color: black;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        toolbar = QHBoxLayout()
        
        btn_add = QPushButton(" + Тыйым салынғандарға қосу")
        btn_add.setFixedSize(250, 35)
        btn_add.setCursor(Qt.PointingHandCursor)
        btn_add.clicked.connect(self.add_ban)
        btn_add.setStyleSheet("""
            QPushButton { 
                background-color: white; 
                color: #D32F2F; 
                border: 1px solid #D32F2F; 
                border-radius: 4px; font-weight: bold; font-size: 13px;
            }
            QPushButton:hover { background-color: #FFEBEE; }
        """)
        toolbar.addWidget(btn_add)

        btn_remove = QPushButton(" Тыйымды алып тастау")
        btn_remove.setFixedSize(200, 35)
        btn_remove.setCursor(Qt.PointingHandCursor)
        btn_remove.clicked.connect(self.remove_ban)
        btn_remove.setStyleSheet("""
            QPushButton { 
                background-color: white; 
                color: #2E7D32; 
                border: 1px solid #2E7D32; 
                border-radius: 4px; font-weight: bold; font-size: 13px;
            }
            QPushButton:hover { background-color: #E8F5E9; }
        """)
        toolbar.addWidget(btn_remove)

        toolbar.addStretch()

        search_lbl = QLabel("🔍")
        search_lbl.setStyleSheet("color: #555; margin-right: 5px;")
        toolbar.addWidget(search_lbl)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Атауы, себебі бойынша іздеу...")
        self.search_input.setFixedWidth(300)
        self.search_input.textChanged.connect(self.filter_table)
        toolbar.addWidget(self.search_input)

        btn_refresh = QPushButton(" Жаңарту")
        btn_refresh.setFixedSize(100, 35)
        btn_refresh.clicked.connect(self.load_data)
        btn_refresh.setStyleSheet("""
            QPushButton { 
                background-color: white; color: #1976D2; border: 1px solid #1976D2; border-radius: 4px; font-weight: bold;
            }
            QPushButton:hover { background-color: #E3F2FD; }
        """)
        toolbar.addWidget(btn_refresh)
        
        layout.addLayout(toolbar)

        self.table = QTableWidget()
        columns = ["Атауы", "Штрих-код", "Санаты", "Тыйым салу себебі", "Тыйым салынған күні", "Тыйым салған"]
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch) 
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch) 
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        
        layout.addWidget(self.table)

        footer = QHBoxLayout()
        self.status_lbl = QLabel("Барлық тыйым салынған тауарлар: 0")
        footer.addWidget(self.status_lbl)
        
        footer.addStretch()
        
        btn_close = QPushButton("Жабу")
        btn_close.setFixedSize(120, 35)
        btn_close.clicked.connect(self.close)
        btn_close.setStyleSheet("""
            QPushButton { background-color: #607D8B; color: white; border-radius: 4px; font-weight: bold; border: none; font-size: 14px;}
            QPushButton:hover { background-color: #546E7A; }
        """)
        footer.addWidget(btn_close)
        
        layout.addLayout(footer)

        self.load_data()

    def load_data(self):
        self.table.setRowCount(0)
        self.banned_data = self.db.get_banned_items()
        self.populate_table(self.banned_data)

    def populate_table(self, data):
        self.table.setRowCount(len(data))
        for row, item in enumerate(data):
            name_item = QTableWidgetItem(str(item[1]))
            name_item.setData(Qt.UserRole, item[0]) 
            self.table.setItem(row, 0, name_item)
            
            self.table.setItem(row, 1, QTableWidgetItem(str(item[2] if item[2] else "")))
            self.table.setItem(row, 2, QTableWidgetItem(str(item[3])))
            self.table.setItem(row, 3, QTableWidgetItem(str(item[4])))
            self.table.setItem(row, 4, QTableWidgetItem(str(item[5])))
            self.table.setItem(row, 5, QTableWidgetItem(str(item[6])))
            
        self.status_lbl.setText(f"Барлық тыйым салынған тауарлар: {len(data)}")

    def add_ban(self):
        dialog = BanSelectionDialog(self.db, self)
        if dialog.exec() == 1:
            if dialog.selected_item_id:
                if self.db.ban_item(dialog.selected_item_id, dialog.reason):
                    self.load_data()
                    
                    msg = QMessageBox(self)
                    msg.setWindowTitle("Сәтті")
                    msg.setText("Тауар тыйым салынғандарға қосылды.")
                    msg.setStyleSheet("QLabel{color: black;} QPushButton{color: black; background: white; border: 1px solid gray; padding: 5px;}")
                    msg.exec()
                else:
                    QMessageBox.warning(self, "Қате", "Тауарға тыйым салу мүмкін болмады (ол тізімде бар болуы мүмкін).")

    def remove_ban(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Назар аударыңыз", "Тыйымды алып тастау үшін қатарды таңдаңыз")
            return
            
        ban_id = self.table.item(row, 0).data(Qt.UserRole)
        name = self.table.item(row, 0).text()
        
        msg = QMessageBox(self)
        msg.setWindowTitle("Тыйымды алып тастау")
        msg.setText(f"'{name}' тауарын сатуға рұқсат етесіз бе?")
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg.setStyleSheet("QLabel{color: black;} QPushButton{color: black; background: white; border: 1px solid gray; padding: 5px;}")
        
        if msg.exec() == QMessageBox.Yes:
            self.db.unban_item(ban_id)
            self.load_data()

    def filter_table(self, text):
        text = text.lower()
        if hasattr(self, 'banned_data'):
            filtered = []
            for item in self.banned_data:
                if (text in str(item[1]).lower() or 
                    text in str(item[2]).lower() or 
                    text in str(item[4]).lower()):
                    filtered.append(item)
            self.populate_table(filtered)