import sys
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QLabel, QLineEdit, 
                               QPushButton, QComboBox, QSpinBox, QMessageBox, 
                               QFrame, QGroupBox, QFormLayout)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QIcon

class SetupWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("MarketFlow бастапқы баптаулары")
        self.resize(550, 650)
        self.db = db
        
        self.setStyleSheet("""
            QDialog { background-color: #F5F6FA; }
            
            QLabel { 
                font-family: 'Segoe UI'; 
                font-size: 14px; 
                color: black; 
                font-weight: bold;
            }
            
            QLineEdit, QComboBox, QSpinBox {
                background-color: white;
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                padding: 12px;
                font-size: 14px;
                color: black;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
                border: 2px solid #2563EB;
            }
            
            QGroupBox {
                background-color: white;
                border: 1px solid #E5E7EB;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 20px;
            }
            
            QPushButton {
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 15px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #1D4ED8; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 40, 30, 40)
        layout.setSpacing(20)

        lbl_welcome = QLabel("MarketFlow-ға қош келдіңіз!")
        lbl_welcome.setStyleSheet("font-size: 24px; color: #111827; margin-bottom: 5px;")
        lbl_welcome.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_welcome)

        lbl_sub = QLabel("Жұмыс кеңістігіңізді реттеп алайық")
        lbl_sub.setStyleSheet("font-size: 14px; color: #6B7280; font-weight: normal;")
        lbl_sub.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_sub)

        form_group = QGroupBox()
        form_layout = QVBoxLayout(form_group)
        form_layout.setSpacing(15)
        form_layout.setContentsMargins(20, 20, 20, 20)

        form_layout.addWidget(QLabel("Бизнес атауы *"))
        self.inp_name = QLineEdit()
        self.inp_name.setPlaceholderText("Мысалы: 'Дәмді' дүкені")
        form_layout.addWidget(self.inp_name)

        form_layout.addWidget(QLabel("Санат / Тауаша *"))
        self.combo_niche = QComboBox()
        self.combo_niche.addItems([
            "Азық-түлік дүкені", 
            "Киім және аяқ киім", 
            "Дәріхана", 
            "Құрылыс материалдары", 
            "Косметика және парфюмерия",
            "Электроника",
            "Қызмет көрсету",
            "Басқа"
        ])
        self.combo_niche.setStyleSheet("QComboBox { color: black; } QListView { color: black; background: white; }")
        form_layout.addWidget(self.combo_niche)

        form_layout.addWidget(QLabel("Иесінің Email-і"))
        self.inp_email = QLineEdit()
        self.inp_email.setPlaceholderText("owner@example.com")
        form_layout.addWidget(self.inp_email)

        count_layout = QVBoxLayout()
        
        lbl_outlets = QLabel("Сауда нүктелерінің саны")
        self.spin_outlets = QSpinBox()
        self.spin_outlets.setRange(1, 100)
        
        lbl_warehouses = QLabel("Қоймалар саны")
        self.spin_warehouses = QSpinBox()
        self.spin_warehouses.setRange(1, 50)

        form_layout.addWidget(lbl_outlets)
        form_layout.addWidget(self.spin_outlets)
        form_layout.addWidget(lbl_warehouses)
        form_layout.addWidget(self.spin_warehouses)

        layout.addWidget(form_group)
        layout.addStretch()

        btn_start = QPushButton("Жұмысты бастау 🚀")
        btn_start.setCursor(Qt.PointingHandCursor)
        btn_start.clicked.connect(self.save_and_start)
        layout.addWidget(btn_start)

    def save_and_start(self):
        name = self.inp_name.text().strip()
        niche = self.combo_niche.currentText()
        email = self.inp_email.text().strip()
        outlets = self.spin_outlets.value()
        warehouses = self.spin_warehouses.value()

        if not name:
            QMessageBox.warning(self, "Қате", "Бизнес атауын енгізіңіз!")
            return

        if self.db.save_business_info(name, niche, email, outlets, warehouses):
            QMessageBox.information(self, "Дайын", "Баптау аяқталды! Қош келдіңіз.")
            self.accept() 
        else:
            QMessageBox.critical(self, "Қате", "Баптауларды сақтау мүмкін болмады.")