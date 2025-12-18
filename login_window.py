import os
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QFrame, QMessageBox, 
                               QStackedWidget, QWidget, QGraphicsDropShadowEffect)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor, QIcon

class LoginWindow(QDialog):
    login_success = Signal(str, str)

    def __init__(self, db):
        super().__init__()
        self.setWindowTitle("Жүйеге кіру")
        self.resize(500, 400)
        self.db = db
        self.selected_role_mode = None 

        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.setStyleSheet("""
            QWidget#MainFrame {
                background-color: white;
                border-radius: 15px;
                border: 1px solid #D1D5DB;
            }
            QLabel { font-family: 'Segoe UI'; color: black; }
            
            QLineEdit {
                background-color: #F9FAFB;
                border: 1px solid #D1D5DB;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
                color: black;
            }
            QLineEdit:focus { border: 2px solid #3B82F6; background-color: white; }

            QPushButton.role-btn {
                background-color: white;
                border: 2px solid #E5E7EB;
                border-radius: 12px;
                font-size: 16px;
                font-weight: bold;
                color: black;
                padding: 20px;
                text-align: center;
            }
            QPushButton.role-btn:hover {
                border-color: #3B82F6;
                background-color: #EFF6FF;
            }

            QPushButton#btn_login {
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton#btn_login:hover { background-color: #1D4ED8; }

            QPushButton#btn_back {
                border: none;
                background: transparent;
                color: #6B7280;
                font-size: 14px;
            }
            QPushButton#btn_back:hover { color: black; text-decoration: underline; }
            
            QPushButton#btn_close_app {
                border: none; background: transparent; color: #999; font-size: 16px;
            }
            QPushButton#btn_close_app:hover { color: red; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        self.main_frame = QFrame()
        self.main_frame.setObjectName("MainFrame")
        
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 50))
        shadow.setOffset(0, 5)
        self.main_frame.setGraphicsEffect(shadow)
        
        frame_layout = QVBoxLayout(self.main_frame)
        frame_layout.setContentsMargins(30, 20, 30, 30)

        header = QHBoxLayout()
        header.addStretch()
        btn_close = QPushButton("✕")
        btn_close.setObjectName("btn_close_app")
        btn_close.setFixedSize(30, 30)
        btn_close.clicked.connect(self.close)
        header.addWidget(btn_close)
        frame_layout.addLayout(header)

        self.lbl_title = QLabel("MarketFlow POS")
        self.lbl_title.setAlignment(Qt.AlignCenter)
        self.lbl_title.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 10px;")
        frame_layout.addWidget(self.lbl_title)

        self.stack = QStackedWidget()
        frame_layout.addWidget(self.stack)

        page_role = QWidget()
        role_layout = QVBoxLayout(page_role)
        role_layout.setSpacing(15)
        
        lbl_select = QLabel("Кіру режимін таңдаңыз:")
        lbl_select.setAlignment(Qt.AlignCenter)
        lbl_select.setStyleSheet("color: #6B7280; font-size: 14px;")
        role_layout.addWidget(lbl_select)

        btn_owner = QPushButton("👔 Иесі\n(Администратор)")
        btn_owner.setProperty("class", "role-btn")
        btn_owner.setCursor(Qt.PointingHandCursor)
        btn_owner.clicked.connect(lambda: self.go_to_login("owner"))
        role_layout.addWidget(btn_owner)

        btn_seller = QPushButton("🛒 Сатушы\n(Кассир)")
        btn_seller.setProperty("class", "role-btn")
        btn_seller.setCursor(Qt.PointingHandCursor)
        btn_seller.clicked.connect(lambda: self.go_to_login("seller"))
        role_layout.addWidget(btn_seller)
        
        role_layout.addStretch()
        self.stack.addWidget(page_role)

        page_login = QWidget()
        login_layout = QVBoxLayout(page_login)
        login_layout.setSpacing(15)

        self.lbl_role_title = QLabel("Кіру")
        self.lbl_role_title.setAlignment(Qt.AlignCenter)
        self.lbl_role_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #374151;")
        login_layout.addWidget(self.lbl_role_title)

        self.inp_user = QLineEdit()
        self.inp_user.setPlaceholderText("Логин")
        login_layout.addWidget(self.inp_user)

        self.inp_pass = QLineEdit()
        self.inp_pass.setPlaceholderText("Құпия сөз")
        self.inp_pass.setEchoMode(QLineEdit.Password)
        self.inp_pass.returnPressed.connect(self.check_auth) 
        login_layout.addWidget(self.inp_pass)

        btn_enter = QPushButton("Кіру")
        btn_enter.setObjectName("btn_login")
        btn_enter.setCursor(Qt.PointingHandCursor)
        btn_enter.clicked.connect(self.check_auth)
        login_layout.addWidget(btn_enter)

        btn_back = QPushButton("← Артқа қайту")
        btn_back.setObjectName("btn_back")
        btn_back.setCursor(Qt.PointingHandCursor)
        btn_back.clicked.connect(self.go_back)
        login_layout.addWidget(btn_back, alignment=Qt.AlignCenter)
        
        login_layout.addStretch()
        self.stack.addWidget(page_login)

        layout.addWidget(self.main_frame)

    def go_to_login(self, mode):
        self.selected_role_mode = mode
        if mode == "owner":
            self.lbl_role_title.setText("Басшылыққа кіру")
        else:
            self.lbl_role_title.setText("Кассирге кіру")
        
        self.inp_user.clear()
        self.inp_pass.clear()
        self.stack.setCurrentIndex(1) 
        self.inp_user.setFocus()

    def go_back(self):
        self.stack.setCurrentIndex(0) 

    def check_auth(self):
        username = self.inp_user.text().strip()
        password = self.inp_pass.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Қате", "Логин мен құпия сөзді енгізіңіз")
            return

        employee = self.db.check_credentials(username, password)

        if employee:
            emp_id, name, surname, position = employee
            
            if self.selected_role_mode == "owner":
                if position in ["Администратор", "Менеджер"]:
                    self.login_success.emit("owner", f"{name} {surname}")
                    self.accept()
                else:
                    QMessageBox.warning(self, "Кіруге тыйым салынды", f"'{position}' лауазымындағы қызметкер Иесі ретінде кіре алмайды!")
            
            elif self.selected_role_mode == "seller":
                self.login_success.emit("seller", f"{name} {surname}")
                self.accept()
        else:
            QMessageBox.critical(self, "Қате", "Логин немесе құпия сөз қате")