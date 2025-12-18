import sys
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QFrame, QMessageBox, QWidget, 
                               QCheckBox, QListWidget, QListWidgetItem, QAbstractItemView)
from PySide6.QtCore import Qt, Signal

class SaleCardWidget(QFrame):
    def __init__(self, sale_id, doc_num, date, total, items_count, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        top = QHBoxLayout()
        top.addWidget(QLabel(f"<b>{doc_num}</b>"))
        top.addStretch()
        top.addWidget(QLabel(f"<b>{total:,.2f} ₸</b>"))
        layout.addLayout(top)
        
        layout.addWidget(QLabel(f"{date} | Тауарлар: {items_count}"))

class ProductCardWidget(QFrame):
    selectionChanged = Signal()

    def __init__(self, item_data, parent=None):
        super().__init__(parent)
        self.item_data = item_data
        self.item_id = item_data[5]
        self.price = float(item_data[3])
        self.qty_bought = float(item_data[2])
        self.total_sum = float(item_data[4])
        
        layout = QHBoxLayout(self)
        self.checkbox = QCheckBox()
        
        self.checkbox.stateChanged.connect(self.emit_signal)
        
        layout.addWidget(self.checkbox)
        
        info = QVBoxLayout()
        info.addWidget(QLabel(f"<b>{item_data[0]}</b>"))
        info.addWidget(QLabel(f"{self.qty_bought} дана x {self.price} ₸"))
        layout.addLayout(info)
        
        layout.addStretch()
        layout.addWidget(QLabel(f"<b>{self.total_sum} ₸</b>"))

    def emit_signal(self, state):
        self.selectionChanged.emit()

    def is_checked(self): 
        return self.checkbox.isChecked()

class ReturnWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Тауарды қайтару")
        self.resize(900, 600)
        self.db = db
        self.current_sale_id = None
        
        layout = QHBoxLayout(self)
        
        left = QVBoxLayout()
        left.addWidget(QLabel("Сату тарихы"))
        self.sales_list = QListWidget()
        self.sales_list.itemClicked.connect(self.load_details)
        left.addWidget(self.sales_list)
        layout.addLayout(left, stretch=1)
        
        right = QVBoxLayout()
        right.addWidget(QLabel("Чектегі тауарлар"))
        self.prods_list = QListWidget()
        self.prods_list.setSelectionMode(QAbstractItemView.NoSelection)
        right.addWidget(self.prods_list)
        
        self.btn_return = QPushButton("Таңдалғанды қайтару")
        self.btn_return.clicked.connect(self.process_return)
        self.btn_return.setEnabled(False)
        self.btn_return.setStyleSheet("background-color: #d32f2f; color: white; padding: 10px;")
        right.addWidget(self.btn_return)
        layout.addLayout(right, stretch=2)
        
        self.load_history()

    def load_history(self):
        self.sales_list.clear()
        sales = self.db.get_last_sales()
        for s in sales:
            item = QListWidgetItem(self.sales_list)
            widget = SaleCardWidget(s[0], s[1], s[2], float(s[3]), s[5])
            item.setSizeHint(widget.sizeHint())
            item.setData(Qt.UserRole, s[0])
            self.sales_list.setItemWidget(item, widget)

    def load_details(self, item):
        self.current_sale_id = item.data(Qt.UserRole)
        self.prods_list.clear()
        items = self.db.get_sale_details(self.current_sale_id)
        for i in items:
            l_item = QListWidgetItem(self.prods_list)
            widget = ProductCardWidget(i)
            l_item.setSizeHint(widget.sizeHint())
            widget.selectionChanged.connect(self.update_btn)
            self.prods_list.setItemWidget(l_item, widget)
        self.update_btn()

    def update_btn(self):
        total = 0
        has_checked = False
        for i in range(self.prods_list.count()):
            w = self.prods_list.itemWidget(self.prods_list.item(i))
            if w.is_checked():
                total += w.total_sum
                has_checked = True
        self.btn_return.setText(f"Қайтару ({total} ₸)")
        self.btn_return.setEnabled(has_checked)

    def process_return(self):
        items = []
        for i in range(self.prods_list.count()):
            w = self.prods_list.itemWidget(self.prods_list.item(i))
            if w.is_checked():
                items.append({
                    'barcode': w.item_data[1],
                    'qty': w.qty_bought,
                    'price': w.price
                })
        
        if self.db.process_customer_return(self.current_sale_id, items):
            QMessageBox.information(self, "Сәтті", "Қайтару рәсімделді!")
            self.load_history()
            self.prods_list.clear()