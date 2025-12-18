import sys
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QFrame, QComboBox, QMessageBox, QAbstractItemView,
                               QDoubleSpinBox, QSpinBox, QFormLayout, QWidget)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

GLOBAL_STYLE = """
    QWidget { color: black; font-family: 'Segoe UI'; }
    QDialog { background-color: #F3F4F6; }
    QLineEdit, QSpinBox, QDoubleSpinBox { background-color: white; color: black; border: 1px solid #D1D5DB; border-radius: 4px; padding: 6px; }
    QComboBox { background-color: white; color: black; border: 1px solid #D1D5DB; padding: 5px; }
    QTableWidget { background-color: white; color: black; border: 1px solid #D1D5DB; gridline-color: #F3F4F6; }
    QHeaderView::section { background-color: #F9FAFB; color: black; border-bottom: 2px solid #E5E7EB; padding: 8px; font-weight: bold; }
    QTableWidget::item { color: black; }
    QTableWidget::item:selected { background-color: #E0F2FE; color: black; }
    QPushButton.tool-btn { background-color: white; border: 1px solid #D1D5DB; border-radius: 4px; }
    QPushButton.tool-btn:hover { background-color: #E5E7EB; }
    QMessageBox { background-color: white; color: black; }
"""

class EditProductDialog(QDialog):
    def __init__(self, data, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Тауарды өңдеу")
        self.resize(400, 350)
        self.setStyleSheet(GLOBAL_STYLE)
        
        self.data = data
        self.db = db

        self.p_id = data[0]
        
        name_val = str(data[1]) if data[1] else ""
        barcode_val = str(data[2]) if data[2] else ""
        article_val = str(data[3]) if data[3] else ""
        price_out_val = float(data[6]) if data[6] else 0.0

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Атауы:"))
        self.inp_name = QLineEdit(name_val)
        layout.addWidget(self.inp_name)

        layout.addWidget(QLabel("Штрих-код:"))
        self.inp_barcode = QLineEdit(barcode_val)
        layout.addWidget(self.inp_barcode)
        
        layout.addWidget(QLabel("Артикул:"))
        self.inp_article = QLineEdit(article_val)
        layout.addWidget(self.inp_article)

        layout.addWidget(QLabel("Сату бағасы:"))
        self.inp_price = QDoubleSpinBox()
        self.inp_price.setMaximum(999999999)
        self.inp_price.setValue(price_out_val)
        layout.addWidget(self.inp_price)

        layout.addStretch()

        btn_save = QPushButton("Сақтау")
        btn_save.clicked.connect(self.save)
        btn_save.setStyleSheet("background-color: #2563EB; color: white; padding: 10px; font-weight: bold; border-radius: 5px;")
        layout.addWidget(btn_save)

    def save(self):
        new_name = self.inp_name.text()
        new_barcode = self.inp_barcode.text()
        new_article = self.inp_article.text()
        new_price = self.inp_price.value()

        try:
            cursor = self.db.conn.cursor()
            cursor.execute("""
                UPDATE inventory 
                SET name = %s, barcode = %s, article = %s, price_out = %s
                WHERE id = %s
            """, (new_name, new_barcode, new_article, new_price, self.p_id))
            self.db.conn.commit()
            
            QMessageBox.information(self, "Сәтті", "Тауар сәтті жаңартылды!")
            self.accept() 
        except Exception as e:
            self.db.conn.rollback()
            QMessageBox.critical(self, "Қате", f"Өзгерістерді сақтау мүмкін болмады:\n{e}")

class WarehouseStateWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Қойма жағдайы")
        self.resize(1300, 700)
        self.db = db
        self.all_products = [] 

        self.setStyleSheet(GLOBAL_STYLE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header_frame = QFrame()
        header_frame.setFixedHeight(50)
        header_frame.setStyleSheet("background-color: #E5E7EB; border: none;")
        h_layout = QHBoxLayout(header_frame)
        h_layout.addWidget(QLabel("Қойма жағдайы"))
        layout.addWidget(header_frame)

        toolbar = QFrame()
        toolbar.setFixedHeight(60)
        toolbar.setStyleSheet("background-color: white; border-bottom: 1px solid #E5E7EB;")
        t_layout = QHBoxLayout(toolbar)
        
        t_layout.addWidget(QLabel("Іздеу:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Атауы, штрих-код енгізіңіз...")
        self.search_input.setFixedWidth(250)
        self.search_input.textChanged.connect(self.filter_table)
        t_layout.addWidget(self.search_input)

        t_layout.addStretch()

        tools = [
            ("edit", "✏️", "Өңдеу"),
            ("delete", "🗑️", "Жою"),
            ("refresh", "🔄", "Жаңарту")
        ]

        for name, symbol, tooltip in tools:
            btn = QPushButton(symbol)
            btn.setObjectName(name)
            btn.setProperty("class", "tool-btn")
            btn.setFixedSize(40, 35)
            btn.setToolTip(tooltip)
            btn.clicked.connect(lambda ch=False, n=name: self.toolbar_action(n))
            t_layout.addWidget(btn)

        layout.addWidget(toolbar)

        self.table = QTableWidget()
        columns = [
            "Тауар атауы", "Штрих-код", "Бөлшек баға", "Жеңілдікпен баға",
            "Саны", "Өзіндік құн", "Үстеме баға", "Мин қалдық", 
            "Артикул", "Қойма", "Өлшем", "Көтерме баға"
        ]
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        
        self.table.doubleClicked.connect(lambda: self.toolbar_action("edit"))

        layout.addWidget(self.table)

        self.load_data()

    def load_data(self):
        try:
            self.all_products = self.db.get_all_inventory()
            self.update_table(self.all_products)
        except Exception as e:
            print(f"Жүктеу қатесі: {e}")

    def update_table(self, data_list):
        self.table.setRowCount(0)
        
        for data in data_list:
            
            p_id = data[0]
            name = str(data[1]) if data[1] else ""
            barcode = str(data[2]) if data[2] else ""
            article = str(data[3]) if data[3] else ""
            qty = float(data[4]) if data[4] else 0.0
            price_in = float(data[5]) if data[5] else 0.0
            price_out = float(data[6]) if data[6] else 0.0
            loc_name = str(data[7]) if data[7] else ""

            row_idx = self.table.rowCount()
            self.table.insertRow(row_idx)

            self.table.setItem(row_idx, 0, QTableWidgetItem(name))
            self.table.setItem(row_idx, 1, QTableWidgetItem(barcode))
            self.table.setItem(row_idx, 2, QTableWidgetItem(f"{price_out:,.2f}"))
            self.table.setItem(row_idx, 3, QTableWidgetItem(""))
            qty_item = QTableWidgetItem(str(qty))
            qty_item.setTextAlignment(Qt.AlignCenter)
            if qty <= 0: qty_item.setForeground(QColor("red"))
            self.table.setItem(row_idx, 4, qty_item)
            self.table.setItem(row_idx, 5, QTableWidgetItem(f"{price_in:,.2f}"))
            self.table.setItem(row_idx, 6, QTableWidgetItem(""))
            self.table.setItem(row_idx, 7, QTableWidgetItem(""))
            self.table.setItem(row_idx, 8, QTableWidgetItem(article))
            self.table.setItem(row_idx, 9, QTableWidgetItem(loc_name))
            
            self.table.item(row_idx, 0).setData(Qt.UserRole, p_id)

    def filter_table(self):
        text = self.search_input.text().lower().strip()
        filtered = []
        for p in self.all_products:
            name = str(p[1]).lower() if p[1] else ""
            barcode = str(p[2]).lower() if p[2] else ""
            article = str(p[3]).lower() if p[3] else ""
            
            if text in name or text in barcode or text in article:
                filtered.append(p)
        self.update_table(filtered)

    def toolbar_action(self, action_name):
        if action_name == "refresh":
            self.load_data()
            return

        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Қате", "Тізімнен тауарды таңдаңыз!")
            return

        p_id = self.table.item(row, 0).data(Qt.UserRole)

        product_data = None
        for item in self.all_products:
            if item[0] == p_id:
                product_data = item
                break
        
        if not product_data:
            return

        if action_name == "edit":
            dialog = EditProductDialog(product_data, self.db, self)
            if dialog.exec() == 1:
                self.load_data() 

        elif action_name == "delete":
            name = product_data[1]
            reply = QMessageBox.question(self, "Жою", 
                f"Сіз '{name}' тауарын жоюға сенімдісіз бе?",
                QMessageBox.Yes | QMessageBox.No)
            
            if reply == QMessageBox.Yes:
                try:
                    cursor = self.db.conn.cursor()
                    cursor.execute("DELETE FROM inventory WHERE id = %s", (p_id,))
                    self.db.conn.commit()
                    self.load_data() 
                    QMessageBox.information(self, "Сәтті", "Тауар жойылды.")
                except Exception as e:
                    self.db.conn.rollback()
                    QMessageBox.critical(self, "Қате", f"Жою мүмкін болмады:\n{e}")