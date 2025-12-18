import sys
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QLabel, QLineEdit, 
                               QPushButton, QComboBox, QSpinBox, QMessageBox, 
                               QFrame, QGroupBox, QScrollArea, QWidget)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QIcon

class SetupWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("MarketFlow бастапқы баптаулары")
        self.resize(500, 700) 
        self.db = db
        
        # === ДИЗАЙНДЫ ТҮЗЕТУ (STYLE SHEET) ===
        self.setStyleSheet("""
            /* Барлық терезенің фонын ашық қыламыз */
            QDialog, QWidget { 
                background-color: #F5F6FA; 
                color: #333333;
                font-family: 'Segoe UI', sans-serif;
            }
            
            /* Тақырыптар */
            QLabel { 
                font-size: 13px; 
                font-weight: bold;
                color: #2D3748;
            }
            
            /* Енгізу өрістері */
            QLineEdit, QComboBox, QSpinBox {
                background-color: #FFFFFF;
                border: 1px solid #CBD5E0;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
                color: black;
                selection-background-color: #2563EB;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
                border: 2px solid #2563EB;
            }
            
            /* Рамка (Group Box) дизайны */
            QGroupBox {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
                margin-top: 25px; /* Тақырып үшін орын қалдыру */
                padding-top: 20px;
                padding-bottom: 20px;
                padding-left: 15px;
                padding-right: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 20px;
                padding: 0 5px;
                color: #2563EB; /* Көк түсті тақырып */
                font-weight: bold;
                font-size: 14px;
                background-color: #F5F6FA; /* Сызық көрінбес үшін фонмен бірдей ету */
            }
            
            /* Батырма */
            QPushButton {
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 14px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #1D4ED8; }
            QPushButton:pressed { background-color: #1E40AF; }
            
            /* Скролл дизайны (жіңішке және әдемі) */
            QScrollArea { border: none; background-color: transparent; }
            QScrollBar:vertical {
                border: none;
                background: #EDF2F7;
                width: 8px;
                margin: 0px; 
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #A0AEC0;
                min-height: 20px;
                border-radius: 4px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """)

        # Негізгі вертикалды лейаут (жиексіз)
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Скролл аймағы (егер экранға сыймаса)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        
        # Ішкі виджет (барлық элементтер осында тұрады)
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        # --- ИНТЕРФЕЙС ЭЛЕМЕНТТЕРІ ---

        # Бас тақырып
        lbl_welcome = QLabel("MarketFlow-ға қош келдіңіз!")
        lbl_welcome.setStyleSheet("font-size: 22px; color: #1A202C; margin-bottom: 5px; border: none;")
        lbl_welcome.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_welcome)

        lbl_sub = QLabel("Жұмысты бастау үшін жүйені баптап алайық")
        lbl_sub.setStyleSheet("font-size: 14px; color: #718096; font-weight: normal; border: none;")
        lbl_sub.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_sub)

        # 1. БИЗНЕС АҚПАРАТЫ (Group Box)
        business_group = QGroupBox("Бизнес туралы ақпарат")
        bus_layout = QVBoxLayout(business_group)
        bus_layout.setSpacing(12)

        bus_layout.addWidget(QLabel("Бизнес атауы *"))
        self.inp_name = QLineEdit()
        self.inp_name.setPlaceholderText("Мысалы: 'Дәмді' дүкені")
        bus_layout.addWidget(self.inp_name)

        bus_layout.addWidget(QLabel("Санат / Ниша *"))
        self.combo_niche = QComboBox()
        self.combo_niche.addItems([
            "Азық-түлік дүкені", "Киім және аяқ киім", "Дәріхана", 
            "Құрылыс материалдары", "Электроника", "Косметика", "Басқа"
        ])
        # Тізімнің ішіндегі стиль
        self.combo_niche.setStyleSheet("QListView { background-color: white; color: black; padding: 5px; }")
        bus_layout.addWidget(self.combo_niche)

        bus_layout.addWidget(QLabel("Иесінің Email-і"))
        self.inp_email = QLineEdit()
        self.inp_email.setPlaceholderText("owner@mail.kz")
        bus_layout.addWidget(self.inp_email)

        # Сандар
        count_layout = QVBoxLayout()
        count_layout.addWidget(QLabel("Сауда нүктелерінің саны"))
        self.spin_outlets = QSpinBox()
        self.spin_outlets.setRange(1, 100)
        count_layout.addWidget(self.spin_outlets)
        
        count_layout.addWidget(QLabel("Қоймалар саны"))
        self.spin_warehouses = QSpinBox()
        self.spin_warehouses.setRange(1, 50)
        count_layout.addWidget(self.spin_warehouses)
        
        bus_layout.addLayout(count_layout)
        layout.addWidget(business_group)

        # 2. АДМИН ТІРКЕУ (Group Box)
        admin_group = QGroupBox("Әкімшіні (Admin) тіркеу")
        admin_layout = QVBoxLayout(admin_group)
        admin_layout.setSpacing(12)

        admin_layout.addWidget(QLabel("Логин *"))
        self.inp_admin_login = QLineEdit()
        self.inp_admin_login.setPlaceholderText("Логин ойлап табыңыз (мысалы: admin)")
        admin_layout.addWidget(self.inp_admin_login)

        admin_layout.addWidget(QLabel("Құпия сөз *"))
        self.inp_admin_pass = QLineEdit()
        self.inp_admin_pass.setPlaceholderText("Құпия сөзді енгізіңіз")
        self.inp_admin_pass.setEchoMode(QLineEdit.Password) 
        admin_layout.addWidget(self.inp_admin_pass)

        layout.addWidget(admin_group)

        layout.addSpacing(10)

        # Батырма
        btn_start = QPushButton("Сақтау және Бастау 🚀")
        btn_start.setCursor(Qt.PointingHandCursor)
        btn_start.clicked.connect(self.save_and_start)
        layout.addWidget(btn_start)
        
        layout.addStretch()

        # Скроллға виджетті орнату
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)

    def save_and_start(self):
        # Деректерді жинау
        name = self.inp_name.text().strip()
        niche = self.combo_niche.currentText()
        email = self.inp_email.text().strip()
        outlets = self.spin_outlets.value()
        warehouses = self.spin_warehouses.value()
        
        admin_name = self.inp_admin_login.text().strip()
        admin_pass = self.inp_admin_pass.text().strip()

        # Тексеру
        if not name:
            QMessageBox.warning(self, "Қате", "Бизнес атауын енгізіңіз!")
            return
        
        if not admin_name or not admin_pass:
            QMessageBox.warning(self, "Қате", "Админнің логині мен паролін міндетті түрде жазыңыз!")
            return

        # Базаға сақтау
        if self.db.save_business_info(name, niche, email, outlets, warehouses, admin_name, admin_pass):
            QMessageBox.information(self, "Дайын", f"Баптау сәтті аяқталды!\n\nКіру деректеріңіз:\nЛогин: {admin_name}\nПароль: {admin_pass}")
            self.accept() 
        else:
            QMessageBox.critical(self, "Қате", "Баптауларды сақтау мүмкін болмады.")