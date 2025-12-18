from PySide6.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QLineEdit, QPushButton, QMessageBox, QFrame, QDoubleSpinBox)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor

class ProductEditDialog(QDialog):
    def __init__(self, db, product_id, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Тауарды өзгерту")
        self.setFixedSize(700, 550)
        self.db = db
        self.product_id = product_id
        
        self.setStyleSheet("""
            QDialog { background-color: #F5F6FA; }
            QLabel { color: black; font-size: 14px; margin-bottom: 2px; }
            QLineEdit, QDoubleSpinBox { 
                background-color: white; 
                color: black; 
                border: 1px solid #ccc; 
                border-radius: 4px; 
                padding: 8px;
                font-size: 14px;
            }
            QLineEdit:focus, QDoubleSpinBox:focus { border: 1px solid #2196F3; }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QFrame()
        header.setStyleSheet("background-color: #E0E0E0; border-bottom: 1px solid #ccc;")
        header.setFixedHeight(50)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 0, 0, 0)
        
        title = QLabel("Тауарды өзгерту")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #333; border: none;")
        header_layout.addWidget(title)
        
        layout.addWidget(header)

        form_widget = QWidget()
        form_layout = QVBoxLayout(form_widget)
        form_layout.setContentsMargins(20, 20, 20, 20)
        form_layout.setSpacing(15)

        form_layout.addWidget(QLabel("Тауар атауы"))
        self.inp_name = QLineEdit()
        form_layout.addWidget(self.inp_name)

        row1 = QHBoxLayout()
        
        v1 = QVBoxLayout()
        v1.addWidget(QLabel("Артикул"))
        self.inp_art = QLineEdit()
        v1.addWidget(self.inp_art)
        row1.addLayout(v1)
        
        v2 = QVBoxLayout()
        v2.addWidget(QLabel("Штрих-код"))
        self.inp_bar = QLineEdit()
        v2.addWidget(self.inp_bar)
        row1.addLayout(v2)
        
        form_layout.addLayout(row1)

        row2 = QHBoxLayout()
        
        v3 = QVBoxLayout()
        v3.addWidget(QLabel("Саны"))
        self.inp_qty = QDoubleSpinBox()
        self.inp_qty.setRange(0, 1000000)
        self.inp_qty.setDecimals(2)
        v3.addWidget(self.inp_qty)
        row2.addLayout(v3)
        
        v4 = QVBoxLayout()
        v4.addWidget(QLabel("Бағасы (анықтама үшін)"))
        self.inp_price_dummy = QLineEdit("0") 
        self.inp_price_dummy.setReadOnly(True) 
        v4.addWidget(self.inp_price_dummy)
        row2.addLayout(v4)
        
        form_layout.addLayout(row2)

        row3 = QHBoxLayout()
        
        v5 = QVBoxLayout()
        v5.addWidget(QLabel("Сату бағасы"))
        self.inp_price_out = QDoubleSpinBox()
        self.inp_price_out.setRange(0, 100000000)
        self.inp_price_out.setDecimals(2)
        v5.addWidget(self.inp_price_out)
        row3.addLayout(v5)
        
        v6 = QVBoxLayout()
        v6.addWidget(QLabel("Жеңілдік"))
        self.inp_discount = QLineEdit("0,00")
        v6.addWidget(self.inp_discount)
        row3.addLayout(v6)
        
        form_layout.addLayout(row3)

        row4 = QHBoxLayout()
        
        v7 = QVBoxLayout()
        v7.addWidget(QLabel("Сатып алу бағасы"))
        self.inp_price_in = QDoubleSpinBox()
        self.inp_price_in.setRange(0, 100000000)
        self.inp_price_in.setDecimals(2)
        v7.addWidget(self.inp_price_in)
        row4.addLayout(v7)
        
        v8 = QVBoxLayout()
        v8.addWidget(QLabel("Қойма"))
        self.inp_warehouse = QLineEdit()
        self.inp_warehouse.setReadOnly(True) 
        v8.addWidget(self.inp_warehouse)
        row4.addLayout(v8)
        
        form_layout.addLayout(row4)
        
        layout.addWidget(form_widget)
        layout.addStretch()

        btn_layout = QHBoxLayout()
        btn_layout.setContentsMargins(20, 10, 20, 20)
        
        btn_layout.addStretch()
        
        btn_cancel = QPushButton("✕ Болдырмау")
        btn_cancel.setFixedSize(120, 40)
        btn_cancel.clicked.connect(self.reject)
        btn_cancel.setStyleSheet("background-color: #D32F2F; color: white; font-weight: bold; border-radius: 5px;")
        btn_layout.addWidget(btn_cancel)

        btn_save = QPushButton("💾 Сақтау")
        btn_save.setFixedSize(140, 40)
        btn_save.clicked.connect(self.save_data)
        btn_save.setStyleSheet("background-color: #43A047; color: white; font-weight: bold; border-radius: 5px;")
        btn_layout.addWidget(btn_save)

        layout.addLayout(btn_layout)

        self.load_data()

    def load_data(self):
        data = self.db.get_product_by_id(self.product_id)
        if data:
            self.inp_name.setText(str(data[1]))
            self.inp_art.setText(str(data[2] if data[2] else ""))
            self.inp_bar.setText(str(data[3]))
            self.inp_qty.setValue(float(data[4]))
            self.inp_price_out.setValue(float(data[5]))
            self.inp_price_in.setValue(float(data[6]))
            self.inp_warehouse.setText(str(data[7]))
            self.inp_price_dummy.setText(str(data[5])) 

    def save_data(self):
        name = self.inp_name.text()
        if not name:
            QMessageBox.warning(self, "Қате", "Атауы бос болмауы керек")
            return

        success = self.db.update_product_details(
            self.product_id,
            name,
            self.inp_art.text(),
            self.inp_bar.text(),
            self.inp_qty.value(),
            self.inp_price_out.value(),
            self.inp_price_in.value()
        )

        if success:
            QMessageBox.information(self, "Сәтті", "Тауар өзгертілді!")
            self.accept() 
        else:
            QMessageBox.critical(self, "Қате", "Деректерді сақтау мүмкін болмады")