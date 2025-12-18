import os
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QComboBox, QMessageBox, 
                               QFrame, QGroupBox)
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QFont

class AddEmployeeWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Қызметкерді қосу")
        self.resize(500, 550)
        self.db = db

        self.setStyleSheet("""
            QDialog { background-color: #F5F6FA; }
            
            QLabel { 
                font-family: 'Segoe UI'; 
                font-size: 14px; 
                color: black; 
                font-weight: bold; 
            }
            
            QLineEdit, QComboBox {
                background-color: white;
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                color: black;
            }
            QLineEdit:focus { border: 1px solid #3B82F6; }

            QGroupBox {
                border: 1px solid #D1D5DB;
                border-radius: 8px;
                margin-top: 20px;
                font-weight: bold;
                color: black;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }

            QPushButton#btn_save {
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 12px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton#btn_save:hover { background-color: #1D4ED8; }

            QPushButton#btn_cancel {
                background-color: #9CA3AF;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 12px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton#btn_cancel:hover { background-color: #6B7280; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 30)
        layout.setSpacing(20)

        lbl_title = QLabel("👤 Жаңа қызметкер")
        lbl_title.setStyleSheet("font-size: 22px; margin-bottom: 10px;")
        lbl_title.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_title)

        form_group = QGroupBox("Жеке деректер және рұқсат")
        form_layout = QVBoxLayout(form_group)
        form_layout.setSpacing(15)
        form_layout.setContentsMargins(20, 30, 20, 20)

        form_layout.addWidget(QLabel("Аты *"))
        self.inp_name = QLineEdit()
        self.inp_name.setPlaceholderText("Атын енгізіңіз")
        form_layout.addWidget(self.inp_name)

        form_layout.addWidget(QLabel("Тегі *"))
        self.inp_surname = QLineEdit()
        self.inp_surname.setPlaceholderText("Тегін енгізіңіз")
        form_layout.addWidget(self.inp_surname)

        form_layout.addWidget(QLabel("Лауазымы"))
        self.combo_pos = QComboBox()
        self.combo_pos.addItems(["Кассир", "Менеджер", "Администратор", "Қоймашы"])
        self.combo_pos.setStyleSheet("QComboBox { color: black; } QListView { color: black; background: white; }")
        form_layout.addWidget(self.combo_pos)

        form_layout.addWidget(QLabel("Логин (кіру үшін) *"))
        self.inp_login = QLineEdit()
        self.inp_login.setPlaceholderText("Логин ойлап табыңыз")
        form_layout.addWidget(self.inp_login)

        form_layout.addWidget(QLabel("Құпия сөз *"))
        self.inp_pass = QLineEdit()
        self.inp_pass.setEchoMode(QLineEdit.Password) 
        self.inp_pass.setPlaceholderText("Құпия сөзді енгізіңіз")
        form_layout.addWidget(self.inp_pass)

        layout.addWidget(form_group)
        layout.addStretch()

        btns_layout = QHBoxLayout()
        
        self.btn_save = QPushButton("Сақтау")
        self.btn_save.setObjectName("btn_save")
        self.btn_save.setCursor(Qt.PointingHandCursor)
        self.btn_save.clicked.connect(self.save_employee)
        
        btn_cancel = QPushButton("Болдырмау")
        btn_cancel.setObjectName("btn_cancel")
        btn_cancel.setCursor(Qt.PointingHandCursor)
        btn_cancel.clicked.connect(self.close)

        btns_layout.addWidget(self.btn_save)
        btns_layout.addSpacing(10)
        btns_layout.addWidget(btn_cancel)
        
        layout.addLayout(btns_layout)

    def save_employee(self):
        name = self.inp_name.text().strip()
        surname = self.inp_surname.text().strip()
        position = self.combo_pos.currentText()
        login = self.inp_login.text().strip()
        password = self.inp_pass.text().strip()

        if not name or not surname or not login or not password:
            QMessageBox.warning(self, "Қате", "Барлық міндетті өрістерді толтырыңыз (*)")
            return

        if self.db.add_employee(name, surname, position, login, password):
            QMessageBox.information(self, "Сәтті", f"{name} {surname} қызметкері қосылды!")
            self.accept()
        else:
            QMessageBox.critical(self, "Қате", "Логин бос емес немесе дерекқор қатесі")