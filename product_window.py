import sys
import random
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, 
                               QLabel, QLineEdit, QComboBox, QPushButton, 
                               QDoubleSpinBox, QSpinBox)
from PySide6.QtCore import Qt

class IncomingProductDialog(QDialog):
    def __init__(self, doc_id=None, product_data=None):
        super().__init__()
        self.setWindowTitle("Тауар карточкасы")
        self.resize(700, 600)
        
        self.product_data = product_data

        self.setStyleSheet("""
            QDialog { background-color: #F4F6F9; font-family: Segoe UI; }
            QLabel { color: #000000; font-size: 14px; margin-top: 5px; }
            QLineEdit, QComboBox, QDoubleSpinBox, QSpinBox {
                color: #000000;
                background-color: white;
                border: 1px solid #D1D5DB;
                border-radius: 4px;
                padding: 6px;
                font-size: 14px;
            }
            .pink-bg { background-color: #FCE4EC; }
            .gray-bg { background-color: #F3F4F6; color: #555; }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)

        tab_lbl = QLabel("Тауар")
        tab_lbl.setStyleSheet("color: #2563EB; font-weight: bold; font-size: 16px; border-bottom: 2px solid #2563EB; padding-bottom: 5px;")
        layout.addWidget(tab_lbl)

        self.add_label(layout, "Тауар атауы")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Атауын енгізіңіз")
        layout.addWidget(self.name_input)

        self.add_label(layout, "Ел, Өндіруші")
        self.country_combo = QComboBox()
        self.country_combo.addItems(["Елді таңдаңыз", "Қазақстан", "Ресей", "Қытай", "Түркия"])
        layout.addWidget(self.country_combo)

        self.add_label(layout, "Сипаттама")
        self.desc_input = QLineEdit()
        self.desc_input.setPlaceholderText("Мысалы: Түпнұсқа")
        layout.addWidget(self.desc_input)

        self.add_label(layout, "Артикул")
        self.sku_input = QLineEdit()
        layout.addWidget(self.sku_input)

        self.add_label(layout, "Штрих-код")
        self.barcode_input = QLineEdit()
        
        if not self.product_data:
            self.barcode_input.setText(self.generate_barcode())
            
        layout.addWidget(self.barcode_input)

        layout.addSpacing(20)

        prices_layout = QHBoxLayout()
        prices_layout.setSpacing(15)

        vbox1 = QVBoxLayout()
        vbox1.addWidget(QLabel("Бағасы KZT"))
        self.price_in = QDoubleSpinBox()
        self.price_in.setRange(0, 100000000)
        self.price_in.setButtonSymbols(QDoubleSpinBox.NoButtons)
        self.price_in.valueChanged.connect(self.calculate_retail)
        vbox1.addWidget(self.price_in)
        prices_layout.addLayout(vbox1)

        vbox2 = QVBoxLayout()
        vbox2.addWidget(QLabel("Саны"))
        self.qty = QSpinBox()
        self.qty.setRange(1, 100000)
        self.qty.setValue(1)
        self.qty.setButtonSymbols(QSpinBox.NoButtons)
        self.qty.setProperty("class", "pink-bg")
        vbox2.addWidget(self.qty)
        prices_layout.addLayout(vbox2)

        vbox3 = QVBoxLayout()
        vbox3.addWidget(QLabel("Үстеме баға %"))
        self.markup = QDoubleSpinBox()
        self.markup.setRange(0, 10000)
        self.markup.setValue(50)
        self.markup.setButtonSymbols(QDoubleSpinBox.NoButtons)
        self.markup.valueChanged.connect(self.calculate_retail)
        vbox3.addWidget(self.markup)
        prices_layout.addLayout(vbox3)

        vbox4 = QVBoxLayout()
        vbox4.addWidget(QLabel("Бөлшек сауда бағасы"))
        self.price_out = QDoubleSpinBox()
        self.price_out.setRange(0, 100000000)
        self.price_out.setReadOnly(True)
        self.price_out.setButtonSymbols(QDoubleSpinBox.NoButtons)
        self.price_out.setProperty("class", "gray-bg")
        vbox4.addWidget(self.price_out)
        prices_layout.addLayout(vbox4)

        layout.addLayout(prices_layout)
        layout.addStretch()

        btns_layout = QHBoxLayout()
        btns_layout.addStretch()

        btn_save = QPushButton("Дайын")
        btn_save.setFixedSize(140, 40)
        btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; border-radius: 5px;")
        btn_save.clicked.connect(self.accept)
        btns_layout.addWidget(btn_save)

        btn_cancel = QPushButton("Болдырмау")
        btn_cancel.setFixedSize(140, 40)
        btn_cancel.setCursor(Qt.PointingHandCursor)
        btn_cancel.setStyleSheet("background-color: #EF4444; color: white; font-weight: bold; border-radius: 5px;")
        btn_cancel.clicked.connect(self.reject)
        btns_layout.addWidget(btn_cancel)

        layout.addLayout(btns_layout)

        if self.product_data:
            self.setWindowTitle("Тауарды өңдеу")
            self.load_data()

    def add_label(self, layout, text):
        lbl = QLabel(text)
        layout.addWidget(lbl)

    def generate_barcode(self):
        digits = [random.randint(0, 9) for _ in range(12)]
        return "".join(map(str, digits))

    def calculate_retail(self):
        cost = self.price_in.value()
        percent = self.markup.value()
        retail = cost + (cost * percent / 100)
        self.price_out.setValue(retail)
    
    def load_data(self):
        d = self.product_data
        self.name_input.setText(str(d.get('name', '')))
        self.country_combo.setCurrentText(str(d.get('country', '')))
        self.desc_input.setText(str(d.get('description', '')))
        self.sku_input.setText(str(d.get('article', '')))
        self.barcode_input.setText(str(d.get('barcode', '')))
        self.qty.setValue(int(d.get('qty', 1)))
        self.price_in.setValue(float(d.get('price_in', 0)))
        self.markup.setValue(float(d.get('markup', 0)))
        self.price_out.setValue(float(d.get('price_out', 0)))

    def get_data(self):
        return {
            'name': self.name_input.text(),
            'country': self.country_combo.currentText(),
            'description': self.desc_input.text(),
            'article': self.sku_input.text(),
            'barcode': self.barcode_input.text(),
            'qty': self.qty.value(),
            'price_in': self.price_in.value(),
            'markup': self.markup.value(),
            'price_out': self.price_out.value()
        }

    def accept(self):
        super().accept()

if __name__ == "__main__":
    from PySide6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    window = IncomingProductDialog()
    window.show()
    sys.exit(app.exec())