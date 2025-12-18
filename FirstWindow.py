import sys
import os
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QLabel, QFrame, QGraphicsDropShadowEffect,
                               QDialog, QLineEdit, QPushButton, QMessageBox)
from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtGui import QFont, QColor, QPixmap, QPainter, QBrush, QPen

from database import Database
from dashboard import OwnerDashboard
from cash_register_window import CashRegisterWindow
from setup_window import SetupWindow
from cash_desk_selection import SelectCashDeskDialog

COLORS = {
    "background": "#F5F6FA",  
    "card_bg": "#FFFFFF",    
    "text_dark": "#000000", 
    "text_gray": "#7D7D7D",   
    "accent": "#E8B055"       
}

class LoginDialog(QDialog):
    def __init__(self, db, role_mode, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Жүйеге кіру")
        self.resize(400, 300)
        self.db = db
        self.role_mode = role_mode
        
        self.setStyleSheet("""
            QDialog { background-color: white; }
            QLabel { font-family: 'Segoe UI'; font-size: 14px; color: black; font-weight: bold; }
            QLineEdit {
                border: 1px solid #D1D5DB; border-radius: 6px; padding: 10px; 
                font-size: 14px; color: black; background-color: #FAFAFA;
            }
            QLineEdit:focus { border: 1px solid #E8B055; background-color: white; }
            QPushButton {
                background-color: #2563EB; color: white; border: none; border-radius: 6px;
                padding: 10px; font-weight: bold; font-size: 14px;
            }
            QPushButton:hover { background-color: #1D4ED8; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 40)
        layout.setSpacing(15)

        role_name = "Иесі" if role_mode == "owner" else "Сатушы"
        title = QLabel(f"Кіру: {role_name}")
        title.setStyleSheet("font-size: 20px; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        layout.addWidget(QLabel("Логин"))
        self.inp_login = QLineEdit()
        self.inp_login.setPlaceholderText("Логинді енгізіңіз")
        layout.addWidget(self.inp_login)

        layout.addWidget(QLabel("Құпия сөз"))
        self.inp_pass = QLineEdit()
        self.inp_pass.setEchoMode(QLineEdit.Password)
        self.inp_pass.setPlaceholderText("Құпия сөзді енгізіңіз")
        self.inp_pass.returnPressed.connect(self.check_login) 
        layout.addWidget(self.inp_pass)

        layout.addStretch()

        btn_login = QPushButton("Кіру")
        btn_login.setCursor(Qt.PointingHandCursor)
        btn_login.clicked.connect(self.check_login)
        layout.addWidget(btn_login)

    def check_login(self):
        login = self.inp_login.text().strip()
        password = self.inp_pass.text().strip()

        if not login or not password:
            QMessageBox.warning(self, "Қате", "Барлық өрістерді толтырыңыз")
            return

        employee = self.db.check_credentials(login, password)
        
        if employee:
            position = employee[3]
            
            if self.role_mode == "owner":
                if position in ["Администратор", "Менеджер"]:
                    self.accept() 
                else:
                    QMessageBox.warning(self, "Кіруге тыйым салынды", "'Кассир' лауазымындағы қызметкер Иесі ретінде кіре алмайды!")
            
            elif self.role_mode == "seller":
                self.accept() 
        else:
            QMessageBox.critical(self, "Қате", "Логин немесе құпия сөз қате")

class RoleCard(QFrame):
    clicked = Signal() 

    def __init__(self, title, subtitle, icon_name, parent=None):
        super().__init__(parent)
        self.setFixedSize(350, 250) 
        self.setCursor(Qt.PointingHandCursor) 
        
        self.setStyleSheet(f"""
            RoleCard {{
                background-color: {COLORS['card_bg']};
                border-radius: 20px;
            }}
            RoleCard:hover {{
                background-color: #FAFAFA;
            }}
        """)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30)
        shadow.setXOffset(0)
        shadow.setYOffset(5)
        shadow.setColor(QColor(0, 0, 0, 20)) 
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(15)

        self.icon_label = QLabel()
        self.load_icon(icon_name)
        layout.addWidget(self.icon_label, alignment=Qt.AlignCenter)

        title_lbl = QLabel(title)
        title_lbl.setFont(QFont("Segoe UI", 14))
        title_lbl.setStyleSheet(f"color: {COLORS['text_dark']};")
        layout.addWidget(title_lbl, alignment=Qt.AlignCenter)

        sub_lbl = QLabel(subtitle)
        sub_lbl.setFont(QFont("Segoe UI", 12))
        sub_lbl.setStyleSheet(f"color: {COLORS['text_gray']};")
        layout.addWidget(sub_lbl, alignment=Qt.AlignCenter)

    def load_icon(self, icon_name):
        path = os.path.join("assets", icon_name)
        if os.path.exists(path):
            pixmap = QPixmap(path)
            pixmap = pixmap.scaled(80, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.icon_label.setPixmap(pixmap)
        else:
            size = 100
            canvas = QPixmap(size, size)
            canvas.fill(Qt.transparent)
            painter = QPainter(canvas)
            painter.setRenderHint(QPainter.Antialiasing)
            
            brush = QBrush(QColor(COLORS['accent']))
            painter.setBrush(brush)
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(0, 0, size, size)
            
            painter.setBrush(Qt.NoBrush)
            pen = QPen(Qt.white, 3)
            painter.setPen(pen)
            painter.drawEllipse(25, 25, 50, 50) 
            
            painter.end()
            self.icon_label.setPixmap(canvas)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()

class WelcomeWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MarketFlow - Қош келдіңіз")
        self.resize(1000, 600)
        
        self.db = Database()
        
        self.setStyleSheet(f"background-color: {COLORS['background']};")

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.addStretch(1)

        header_lbl = QLabel("MARKET FLOW")
        header_font = QFont("Arial Black", 24, QFont.Bold) 
        header_lbl.setFont(header_font)
        header_lbl.setStyleSheet("color: black;")
        header_lbl.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header_lbl)
        
        main_layout.addSpacing(40)

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(40) 
        cards_layout.addStretch(1)

        self.card_seller = RoleCard("MarketFlow", "(Сатушы)", "seller.png")
        self.card_seller.clicked.connect(lambda: self.process_login("seller"))    
        cards_layout.addWidget(self.card_seller)

        self.card_owner = RoleCard("MarketFlow", "(Иесі)", "owner.png")
        self.card_owner.clicked.connect(lambda: self.process_login("owner"))
        cards_layout.addWidget(self.card_owner)

        cards_layout.addStretch(1) 
        
        main_layout.addLayout(cards_layout)
        main_layout.addStretch(2) 

    def process_login(self, role):
        login_dialog = LoginDialog(self.db, role, self)
        
        if login_dialog.exec() == QDialog.Accepted:
            if role == "owner":
                from dashboard import OwnerDashboard
                self.dashboard_window = OwnerDashboard("Бас кеңсе", 0) 
                self.dashboard_window.show()
                self.close()
            else:
                from cash_desk_selection import SelectCashDeskDialog
                desk_dialog = SelectCashDeskDialog(self.db, self)
                
                if desk_dialog.exec() == QDialog.Accepted:
                    shop_name = desk_dialog.selected_desk_name
                    shop_id = desk_dialog.selected_desk_id
                    
                    from cash_register_window import CashRegisterWindow
                    self.cash_window = CashRegisterWindow(self.db, shop_name, shop_id) 
                    self.cash_window.show()
                    self.close()
                else:
                    QMessageBox.warning(self, "Ескерту", "Жұмысты бастау үшін касса таңдау керек!")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    db = Database()
    
    if not db.is_setup_completed():
        setup = SetupWindow(db)
        result = setup.exec()
        
        if result != QDialog.Accepted:
            sys.exit(0)
    
    window = WelcomeWindow() 
    window.show()
    
    sys.exit(app.exec())