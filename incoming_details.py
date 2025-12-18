import sys
from database import Database
from PySide6.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QLineEdit, QComboBox, QDateEdit, 
                               QCheckBox, QPushButton, QListWidget, QMessageBox, QListView)
from PySide6.QtCore import Qt, Signal, QDate
from PySide6.QtGui import QIcon

class SupplierSelectionDialog(QDialog):
    def __init__(self, suppliers, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Жеткізушіні таңдау")
        self.resize(400, 500)
        self.selected_supplier = None

        self.setStyleSheet("""
            QDialog { background-color: #F5F5F5; }
            QListWidget { color: black; background-color: white; border: 1px solid #ccc; font-size: 14px; }
            QListWidget::item { color: black; padding: 5px; }
            QListWidget::item:selected { background-color: #e0e0e0; color: black; }
            QPushButton { padding: 8px; border-radius: 4px; font-weight: bold; }
        """)

        layout = QVBoxLayout(self)

        self.list_widget = QListWidget()
        self.list_widget.addItems(suppliers)
        self.list_widget.itemDoubleClicked.connect(self.select_and_close)
        layout.addWidget(self.list_widget)

        btn_layout = QHBoxLayout()
        btn_select = QPushButton("Таңдау")
        btn_select.clicked.connect(self.select_and_close)
        btn_select.setStyleSheet("background-color: #4CAF50; color: white;")
        
        btn_cancel = QPushButton("Болдырмау")
        btn_cancel.clicked.connect(self.reject)
        btn_cancel.setStyleSheet("background-color: #F44336; color: white;")

        btn_layout.addWidget(btn_select)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)

    def select_and_close(self):
        current_item = self.list_widget.currentItem()
        if current_item:
            self.selected_supplier = current_item.text()
            self.accept()
        else:
            QMessageBox.warning(self, "Назар аударыңыз", "Тізімнен жеткізушіні таңдаңыз!")


class IncomingDetailsDialog(QDialog):
    data_saved = Signal(int, str) 

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Кіріс - Құжат тақырыбы")
        self.resize(900, 600)
        self.db = Database() 
        
        self.setStyleSheet("""
            QDialog { background-color: #F5F5F5; font-family: Segoe UI; }
            QLabel { color: #000000; font-weight: bold; font-size: 14px; }
            
            QLineEdit, QDateEdit { 
                color: #000000; 
                background-color: white; 
                border: 1px solid #ccc; 
                border-radius: 4px;
                padding: 6px;
                font-size: 14px;
            }
            
            QComboBox {
                color: #000000;
                background-color: white;
                border: 1px solid #ccc;
                border-radius: 4px;
                padding: 6px;
                font-size: 14px;
            }
            QComboBox QAbstractItemView {
                color: #000000;
                background-color: white;
                selection-background-color: #e0e0e0;
                selection-color: #000000;
                border: 1px solid #ccc;
            }
            
            QCheckBox { color: #000000; font-size: 14px; }
        """)

        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(15)
        self.layout.setContentsMargins(20, 20, 20, 20)

        row1 = QHBoxLayout()
        
        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        self.add_field(row1, "Күні", self.date_edit, width=150)
        
        self.msg_no = QLineEdit("735")
        self.msg_no.setStyleSheet("background-color: #FCE4EC; border: 1px solid #ccc; border-radius: 4px; padding: 6px; color: black;")
        self.add_field(row1, "Ішкі №", self.msg_no, width=150)
        
        self.warehouse = QComboBox()
        self.warehouse.setView(QListView()) 
        self.load_warehouses_from_db()      
        self.add_field(row1, "Дүкенге түседі (қойма)", self.warehouse, width=250)
        
        self.layout.addLayout(row1)

        cb_start = QCheckBox("Бастапқы қалдықтар")
        self.layout.addWidget(cb_start)

        lbl_supp = QLabel("Жеткізуші")
        self.layout.addWidget(lbl_supp)
        
        supp_layout = QHBoxLayout()
        
        self.supplier_input = QLineEdit()
        self.supplier_input.setPlaceholderText("Жеткізушіні енгізіңіз немесе таңдаңыз...")
        
        self.btn_select_supp = QPushButton("...")
        self.btn_select_supp.setFixedSize(40, 32)
        self.btn_select_supp.setCursor(Qt.PointingHandCursor)
        self.btn_select_supp.clicked.connect(self.open_supplier_list)
        self.btn_select_supp.setStyleSheet("""
            QPushButton { background-color: #E0E0E0; border: 1px solid #ccc; border-radius: 4px; font-weight: bold; color: black; }
            QPushButton:hover { background-color: #D6D6D6; }
        """)

        supp_layout.addWidget(self.supplier_input)
        supp_layout.addWidget(self.btn_select_supp)
        
        self.layout.addLayout(supp_layout)

        self.add_simple_field("Жеткізушінің жүкқұжат нөмірі")

        row_ent = QHBoxLayout()
        self.add_field(row_ent, "Кәсіпорын", QLineEdit(), width=400)
        self.add_field(row_ent, "Жеңілдік %", QLineEdit("0"), width=100)
        row_ent.addStretch()
        self.layout.addLayout(row_ent)

        self.layout.addWidget(QCheckBox("Тауардың сатып алу бағасына ҚҚС қосу"))

        pay_method = QComboBox()
        pay_method.setView(QListView())
        pay_method.addItem("Факт бойынша")
        pay_method.addItem("Кейінге қалдыру")
        self.add_field_v(self.layout, "Төлем әдісі", pay_method)

        self.add_simple_field("Жеткізу партиясы")

        currency = QComboBox()
        currency.setView(QListView())
        currency.addItem("Теңге (KZT)")
        self.add_field_v(self.layout, "Валюта", currency)

        self.layout.addStretch()

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        btn_save = QPushButton("Жазу")
        btn_save.setFixedSize(150, 45)
        btn_save.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; font-weight: bold; border-radius: 6px; font-size: 16px; } QPushButton:hover { background-color: #45a049; }")
        btn_save.clicked.connect(self.save_and_close)
        btn_layout.addWidget(btn_save)

        btn_cancel = QPushButton("Болдырмау")
        btn_cancel.setFixedSize(150, 45)
        btn_cancel.setStyleSheet("QPushButton { background-color: #F44336; color: white; font-weight: bold; border-radius: 6px; font-size: 16px; } QPushButton:hover { background-color: #D32F2F; }")
        btn_cancel.clicked.connect(self.close)
        btn_layout.addWidget(btn_cancel)
        
        btn_layout.addStretch()
        self.layout.addLayout(btn_layout)

    def load_warehouses_from_db(self):
        self.warehouse.clear()
        try:
            locations = self.db.get_locations() 
            
            if locations:
                for loc_id, name in locations:
                    self.warehouse.addItem(name, loc_id)
            else:
                self.warehouse.addItem("Негізгі қойма (әдепкі бойынша)", 0)
                
        except Exception as e:
            print(f"Қоймаларды жүктеу қатесі: {e}")
            self.warehouse.addItem("Қойма (Жүктеу қатесі)", 0)

    def open_supplier_list(self):
        try:
            suppliers = []
            if hasattr(self.db, 'get_all_suppliers'):
                suppliers = self.db.get_all_suppliers()
            
            if not suppliers:
                suppliers = ["Жеткізуші 'Coca-Cola'", "ЖШС 'Рахат'", "ЖК 'Алиев'", "Жергілікті базар"]

            dialog = SupplierSelectionDialog(suppliers, self)
            if dialog.exec() == 1:
                self.supplier_input.setText(dialog.selected_supplier)
                
        except Exception as e:
            print(f"Жеткізушілерді жүктеу қатесі: {e}")
            QMessageBox.warning(self, "Қате", "Жеткізушілер тізімін жүктеу мүмкін болмады.")

    def add_field(self, layout, label_text, widget, width=None):
        container = QVBoxLayout()
        lbl = QLabel(label_text)
        if width: widget.setFixedWidth(width)
        container.addWidget(lbl)
        container.addWidget(widget)
        layout.addLayout(container)

    def add_field_v(self, layout, label_text, widget):
        lbl = QLabel(label_text)
        layout.addWidget(lbl)
        layout.addWidget(widget)

    def add_simple_field(self, label_text):
        lbl = QLabel(label_text)
        inp = QLineEdit()
        self.layout.addWidget(lbl)
        self.layout.addWidget(inp)

    def save_and_close(self):
        supplier_name = self.supplier_input.text()
        if not supplier_name:
            QMessageBox.warning(self, "Қате", "Жеткізушіні көрсетіңіз!")
            return
        
        warehouse_name = self.warehouse.currentText()
        warehouse_id = self.warehouse.currentData()
        if warehouse_id is None: warehouse_id = 0
        
        try:
            if hasattr(self.db, 'save_document_header'):
                doc_id = self.db.save_document_header(supplier_name, warehouse_id) 
            else:
                import random
                doc_id = random.randint(1000, 9999) 

            self.data_saved.emit(doc_id, supplier_name)
            self.accept()
            
        except Exception as e:
            print(f"Сақтау қатесі: {e}")
            QMessageBox.critical(self, "Қате", str(e))
            
    def get_data(self):
        return {
            'date': self.date_edit.date().toString("yyyy-MM-dd"),
            'msg_no': self.msg_no.text(),
            'warehouse': self.warehouse.currentText(),
            'warehouse_id': self.warehouse.currentData(), 
            'supplier': self.supplier_input.text(),
        }