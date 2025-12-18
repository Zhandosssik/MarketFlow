import os
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QComboBox, QTextEdit, 
                               QMessageBox, QFrame, QListView)
from PySide6.QtCore import Qt
from PySide6.QtGui import QDoubleValidator, QFont

class FinancialDocWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Қаржылық құжат")
        self.resize(650, 600)
        self.db = db
        self.doc_type = "income" 

        self.setStyleSheet("""
            QDialog { background-color: white; }
            
            QLabel { 
                font-family: 'Segoe UI'; 
                font-size: 14px; 
                color: black; 
                font-weight: bold;
            }
            
            QLineEdit, QTextEdit {
                background-color: white;
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                color: black;
            }
            
            QComboBox {
                background-color: white;
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                color: black;
            }
            QComboBox::drop-down { border: none; }
            
            QComboBox QAbstractItemView {
                background-color: white;
                color: black;
                selection-background-color: #E5E7EB;
                selection-color: black;
                border: 1px solid #D1D5DB;
                outline: none;
            }

            QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
                border: 1px solid #4CAF50;
            }
            
            QPushButton.btn-income-active {
                background-color: #ECFDF5; 
                border: 2px solid #10B981; 
                color: #059669; 
                font-weight: bold; font-size: 15px; border-radius: 8px; padding: 10px;
            }
            QPushButton.btn-income-inactive {
                background-color: white; 
                border: 1px solid #D1D5DB; 
                color: black; 
                font-weight: bold; font-size: 15px; border-radius: 8px; padding: 10px;
            }

            QPushButton.btn-expense-active {
                background-color: #FEF2F2; 
                border: 2px solid #EF4444; 
                color: #DC2626; 
                font-weight: bold; font-size: 15px; border-radius: 8px; padding: 10px;
            }
            QPushButton.btn-expense-inactive {
                background-color: white; 
                border: 1px solid #D1D5DB; 
                color: black; 
                font-weight: bold; font-size: 15px; border-radius: 8px; padding: 10px;
            }
            
            QPushButton#btn_save {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 12px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton#btn_save:hover { background-color: #45a049; }

            QPushButton#btn_cancel {
                background-color: #6C757D;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 12px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton#btn_cancel:hover { background-color: #5a6268; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 30)
        layout.setSpacing(15)

        header_layout = QHBoxLayout()
        lbl_icon = QLabel("$")
        lbl_icon.setStyleSheet("color: #4CAF50; font-size: 24px; font-weight: bold;")
        lbl_title = QLabel("Қаржылық құжат")
        lbl_title.setStyleSheet("font-size: 22px; font-weight: bold; color: black;")
        header_layout.addWidget(lbl_icon)
        header_layout.addWidget(lbl_title)
        header_layout.addStretch()
        
        btn_x = QPushButton("✕")
        btn_x.setFixedSize(30,30)
        btn_x.clicked.connect(self.close)
        btn_x.setStyleSheet("border: none; font-size: 18px; color: #999;")
        header_layout.addWidget(btn_x)
        
        layout.addLayout(header_layout)
        layout.addSpacing(10)

        layout.addWidget(QLabel("Құжат түрі"))
        type_layout = QHBoxLayout()
        type_layout.setSpacing(20)

        self.btn_income = QPushButton("+ Кіріс")
        self.btn_income.setCheckable(True)
        self.btn_income.setCursor(Qt.PointingHandCursor)
        self.btn_income.clicked.connect(lambda: self.set_type("income"))
        
        self.btn_expense = QPushButton("- Шығыс")
        self.btn_expense.setCheckable(True)
        self.btn_expense.setCursor(Qt.PointingHandCursor)
        self.btn_expense.clicked.connect(lambda: self.set_type("expense"))

        type_layout.addWidget(self.btn_income)
        type_layout.addWidget(self.btn_expense)
        layout.addLayout(type_layout)

        layout.addWidget(QLabel("Санаты"))
        self.combo_cat = QComboBox()
        
        self.combo_cat.setView(QListView()) 
        
        self.combo_cat.addItems(["Санатты таңдаңыз", "Тауар сату", "Тауар сатып алу", 
                                 "Жалға алу", "Жалақы", "Коммуналдық қызметтер", "Басқа"])
        layout.addWidget(self.combo_cat)

        layout.addWidget(QLabel("Сомасы (тг)"))
        self.inp_amount = QLineEdit()
        self.inp_amount.setPlaceholderText("Соманы енгізіңіз")
        self.inp_amount.setValidator(QDoubleValidator(0.0, 999999999.0, 2, self))
        layout.addWidget(self.inp_amount)

        layout.addWidget(QLabel("Сипаттама"))
        self.txt_desc = QTextEdit()
        self.txt_desc.setPlaceholderText("Қаржылық құжаттың сипаттамасын енгізіңіз")
        self.txt_desc.setFixedHeight(120)
        layout.addWidget(self.txt_desc)

        layout.addStretch()

        btns_layout = QHBoxLayout()
        
        self.btn_save = QPushButton("+ Құжатты сақтау")
        self.btn_save.setObjectName("btn_save")
        self.btn_save.setCursor(Qt.PointingHandCursor)
        self.btn_save.clicked.connect(self.save_document)
        
        btn_cancel = QPushButton("Болдырмау")
        btn_cancel.setObjectName("btn_cancel")
        btn_cancel.setCursor(Qt.PointingHandCursor)
        btn_cancel.setFixedWidth(120)
        btn_cancel.clicked.connect(self.close)

        btns_layout.addWidget(self.btn_save)
        btns_layout.addSpacing(15)
        btns_layout.addWidget(btn_cancel)
        
        layout.addLayout(btns_layout)

        self.set_type("income")

    def set_type(self, doc_type):
        self.doc_type = doc_type
        if doc_type == "income":
            self.btn_income.setProperty("class", "btn-income-active")
            self.btn_expense.setProperty("class", "btn-expense-inactive")
        else:
            self.btn_income.setProperty("class", "btn-income-inactive")
            self.btn_expense.setProperty("class", "btn-expense-active")
            
        self.btn_income.setStyle(self.btn_income.style())
        self.btn_expense.setStyle(self.btn_expense.style())

    def save_document(self):
        category = self.combo_cat.currentText()
        amount_str = self.inp_amount.text().replace(",", ".")
        description = self.txt_desc.toPlainText().strip()

        if "Санатты" in category:
            QMessageBox.warning(self, "Қате", "Санатты таңдаңыз!")
            return
        if not amount_str:
            QMessageBox.warning(self, "Қате", "Соманы енгізіңіз!")
            return
        if not description:
            QMessageBox.warning(self, "Қате", "Сипаттама жазу міндетті!")
            return

        try:
            amount = float(amount_str)
        except ValueError:
            QMessageBox.warning(self, "Қате", "Қате сома!")
            return

        if self.db.add_financial_doc(self.doc_type, category, amount, description):
            QMessageBox.information(self, "Сәтті", "Құжат сақталды!")
            self.accept()
        else:
            QMessageBox.critical(self, "Қате", "ДҚ сақтау қатесі")