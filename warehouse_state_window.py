from PySide6.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QLineEdit, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QPushButton, QMessageBox, QComboBox, QFrame, QCheckBox)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QFont, QColor

class WarehouseStateWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Қойма жағдайы")
        self.resize(1300, 700)
        self.db = db
        self.selected_product = None 
        
        self.setStyleSheet("""
            QDialog { background-color: #F5F6FA; }
            
            QLabel { color: black; font-size: 13px; }
            
            QLineEdit, QComboBox { 
                background-color: white; 
                color: black; 
                border: 1px solid #ccc; 
                border-radius: 4px; 
                padding: 6px;
                font-size: 13px;
            }
            
            QTableWidget { 
                background-color: white; 
                color: black; 
                border: 1px solid #ccc; 
                font-size: 13px;
                gridline-color: #E0E0E0;
            }
            QHeaderView::section { 
                background-color: #EFEFEF; 
                color: black; 
                font-weight: bold; 
                border: none; 
                padding: 8px; 
                border-bottom: 2px solid #ccc;
                border-right: 1px solid #ddd;
            }
            QTableWidget::item { 
                padding: 5px; 
                border-bottom: 1px solid #f0f0f0;
                color: black;
            }
            QTableWidget::item:selected { 
                background-color: #D1E8FF; 
                color: black; 
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        top_bar = QHBoxLayout()
        top_bar.addWidget(QLabel("Іздеу:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Іздеу...")
        self.search_input.setFixedWidth(300)
        self.search_input.textChanged.connect(self.filter_table)
        top_bar.addWidget(self.search_input)

        actions = [
            ("edit", "📝", self.edit_item),
            ("delete", "🗑", self.delete_item),
            ("refresh", "🔄", self.load_data),
            ("file", "📄", None),
            ("settings", "⚙", None),
            ("box", "📦", None),
            ("percent", "%", None),
            ("print", "🖨", None)
        ]

        for name, icon_text, func in actions:
            btn = QPushButton(icon_text)
            btn.setFixedSize(35, 35)
            btn.setToolTip(name)
            if func: btn.clicked.connect(func)
            btn.setStyleSheet("QPushButton { background-color: white; border: 1px solid #ccc; border-radius: 4px; color: #555; font-size: 16px; } QPushButton:hover { background-color: #e0e0e0; }")
            top_bar.addWidget(btn)

        top_bar.addStretch()
        top_bar.addWidget(QLabel("Тауар бойынша сүзгілер"))
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["Таңдаңыз...", "Бар", "Жоқ", "Минималды қалдық"])
        self.filter_combo.setFixedWidth(150)
        top_bar.addWidget(self.filter_combo)
        layout.addLayout(top_bar)

        self.table = QTableWidget()
        columns = ["Тауар атауы", "Штрих-код", "Бөлшек баға", "Жеңілдікпен баға", 
                   "Саны", "Өзіндік құн", "Үстеме баға", "Мин қалдық", 
                   "Артикул", "Қойма", "Өлшем", "Көтерме баға"]
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.cellDoubleClicked.connect(self.select_item) 
        layout.addWidget(self.table)

        footer_frame = QFrame()
        footer_frame.setStyleSheet("background-color: #F0F0F0; border-top: 1px solid #ccc;")
        footer_layout = QHBoxLayout(footer_frame)
        footer_layout.setContentsMargins(10, 5, 10, 5)

        self.lbl_total = QLabel("Барлық жазбалар: 0")
        self.lbl_shown = QLabel("Көрсетілген жазбалар: 0")
        footer_layout.addWidget(self.lbl_total)
        footer_layout.addSpacing(20)
        footer_layout.addWidget(self.lbl_shown)
        footer_layout.addStretch()

        btn_prev = QPushButton("<")
        btn_prev.setFixedSize(30, 30)
        lbl_page = QLabel("1")
        lbl_page.setStyleSheet("font-weight: bold; padding: 5px;")
        btn_next = QPushButton(">")
        btn_next.setFixedSize(30, 30)
        
        for w in [btn_prev, btn_next]: w.setStyleSheet("background-color: white; border: 1px solid #ccc; color: black;")
        
        footer_layout.addWidget(QLabel("Қоймадағы тауар"))
        footer_layout.addWidget(btn_prev)
        footer_layout.addWidget(lbl_page)
        footer_layout.addWidget(btn_next)
        footer_layout.addSpacing(20)

        self.btn_select = QPushButton("Таңдау")
        self.btn_select.setFixedSize(120, 35)
        self.btn_select.setCursor(Qt.PointingHandCursor)
        self.btn_select.clicked.connect(self.select_item)
        self.btn_select.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; font-weight: bold; border-radius: 4px; border: none; } QPushButton:hover { background-color: #45a049; }")
        footer_layout.addWidget(self.btn_select)

        layout.addWidget(footer_frame)
        self.load_data()

    def load_data(self):
        self.table.setRowCount(0)
        self.inventory_data = self.db.get_warehouse_state()
        self.populate_table(self.inventory_data)

    def populate_table(self, data):
        self.table.setRowCount(0) 
        
        for row, item in enumerate(data):
            self.table.insertRow(row)
            
            self.table.setItem(row, 0, QTableWidgetItem(str(item[1])))

            self.table.setItem(row, 1, QTableWidgetItem(str(item[2])))

            try:
                price = float(item[6]) if item[6] else 0.0
            except: price = 0.0
            self.table.setItem(row, 2, QTableWidgetItem(f"{price:,.2f}"))

            self.table.setItem(row, 3, QTableWidgetItem("-"))

            try:
                qty = float(item[4]) if item[4] else 0.0
            except: qty = 0.0
            self.table.setItem(row, 4, QTableWidgetItem(str(qty)))

            try:
                price_in = float(item[5]) if item[5] else 0.0
            except: price_in = 0.0
            self.table.setItem(row, 5, QTableWidgetItem(f"{price_in:,.2f}"))

            markup = 0
            if price_in > 0:
                markup = ((price - price_in) / price_in) * 100
            self.table.setItem(row, 6, QTableWidgetItem(f"{markup:.1f}%"))

            self.table.setItem(row, 7, QTableWidgetItem("0"))

            self.table.setItem(row, 8, QTableWidgetItem(str(item[3]) if item[3] else ""))

            loc_name = str(item[7]) if item[7] else "Белгісіз"
            self.table.setItem(row, 9, QTableWidgetItem(loc_name))
            
            self.table.item(row, 0).setData(Qt.UserRole, item[0])
            
    def filter_table(self, text):
        text = text.lower()
        if hasattr(self, 'inventory_data'):
            filtered = []
            for item in self.inventory_data:
                if (text in str(item[1]).lower() or text in str(item[2]).lower() or text in str(item[7]).lower()):
                    filtered.append(item)
            self.populate_table(filtered)

    def select_item(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Назар аударыңыз", "Тізімнен тауарды таңдаңыз!")
            return

        p_id = self.table.item(row, 0).data(Qt.UserRole)
        
        found_item = None
        for item in self.inventory_data:
            if item[0] == p_id:
                found_item = item
                break
        
        if found_item:
            final_tuple = (
                found_item[0], 
                found_item[1], 
                found_item[3], 
                found_item[2], 
                found_item[4], 
                found_item[6]  
            )
            self.selected_product = final_tuple
            self.accept()
        else:
            QMessageBox.warning(self, "Қате", "Тауар деректерін жүктеу мүмкін болмады.")

    def edit_item(self): QMessageBox.information(self, "Ақпарат", "Өңдеу функциясы")
    def delete_item(self): QMessageBox.information(self, "Ақпарат", "Жою функциясы")