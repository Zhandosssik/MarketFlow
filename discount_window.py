import os
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QComboBox, QTextEdit, 
                               QMessageBox, QFrame, QListWidget, QListWidgetItem,
                               QWidget, QGroupBox, QListView)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QDoubleValidator, QFont

class DiscountPolicyWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Жеңілдік саясаты")
        self.resize(900, 600)
        self.db = db

        self.setStyleSheet("""
            QDialog { background-color: #F5F6FA; }
            
            QLabel { color: black; font-family: 'Segoe UI'; font-size: 14px; }
            QGroupBox { 
                color: black; font-weight: bold; border: 1px solid #D1D5DB; 
                border-radius: 6px; margin-top: 20px; font-size: 14px;
            }
            QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top left; padding: 0 5px; }

            QLineEdit, QComboBox, QTextEdit {
                background-color: white;
                border: 1px solid #D1D5DB;
                border-radius: 4px;
                padding: 8px;
                color: black;
                font-size: 13px;
            }
            QLineEdit:focus, QTextEdit:focus { border: 1px solid #E65100; }
            
            QComboBox {
                background-color: white;
                color: black;
                border: 1px solid #D1D5DB;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                color: black;
                selection-background-color: #FFE0B2; 
                selection-color: black;
                border: 1px solid #D1D5DB;
                outline: none;
            }

            QListWidget {
                background-color: white;
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                padding: 10px;
                color: black;
            }
            QListWidget::item {
                border-bottom: 1px solid #EEE;
                padding: 10px;
                color: black;
            }
            QListWidget::item:selected {
                background-color: #FFF3E0;
                color: black;
            }
            
            QPushButton.btn-orange {
                background-color: #D35400;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton.btn-orange:hover { background-color: #E67E22; }

            QPushButton.btn-close {
                background-color: white;
                border: 1px solid #ccc;
                color: black;
                border-radius: 6px;
                padding: 8px 20px;
            }
            QPushButton.btn-close:hover { background-color: #eee; }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        header = QFrame()
        header.setStyleSheet("background-color: #D35400;")
        header.setFixedHeight(50)
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(20, 0, 20, 0)
        
        lbl_title = QLabel("% Жеңілдік саясаты")
        lbl_title.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        
        btn_x = QPushButton("✕")
        btn_x.setFixedSize(30, 30)
        btn_x.clicked.connect(self.close)
        btn_x.setStyleSheet("border: none; color: white; font-size: 18px; background: transparent;")
        
        h_layout.addWidget(lbl_title)
        h_layout.addStretch()
        h_layout.addWidget(btn_x)
        
        main_layout.addWidget(header)

        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(20)

        left_panel = QGroupBox("Жаңа жеңілдік ережесі")
        form_layout = QVBoxLayout(left_panel)
        form_layout.setSpacing(15)
        form_layout.setContentsMargins(15, 25, 15, 15)

        form_layout.addWidget(QLabel("Ереже атауы *"))
        self.inp_name = QLineEdit()
        self.inp_name.setPlaceholderText("Мысалы: 10000 тг-ден асқанда 10% жеңілдік")
        form_layout.addWidget(self.inp_name)

        form_layout.addWidget(QLabel("Жеңілдік түрі *"))
        self.combo_type = QComboBox()
        self.combo_type.setView(QListView()) 
        
        self.combo_type.addItems(["Пайыз (%)", "Белгіленген сома (тг)"])
        form_layout.addWidget(self.combo_type)

        form_layout.addWidget(QLabel("Жеңілдік мөлшері *"))
        self.inp_value = QLineEdit()
        self.inp_value.setValidator(QDoubleValidator(0.0, 1000000.0, 2, self))
        form_layout.addWidget(self.inp_value)

        form_layout.addWidget(QLabel("Сатып алудың ең аз сомасы"))
        self.inp_min = QLineEdit()
        self.inp_min.setText("0")
        self.inp_min.setValidator(QDoubleValidator(0.0, 10000000.0, 2, self))
        form_layout.addWidget(self.inp_min)

        form_layout.addWidget(QLabel("Сипаттама"))
        self.txt_desc = QTextEdit()
        self.txt_desc.setPlaceholderText("Ереже туралы қосымша ақпарат")
        self.txt_desc.setFixedHeight(80)
        form_layout.addWidget(self.txt_desc)

        self.btn_add = QPushButton("💾 Қосу")
        self.btn_add.setProperty("class", "btn-orange")
        self.btn_add.setCursor(Qt.PointingHandCursor)
        self.btn_add.clicked.connect(self.add_rule)
        form_layout.addWidget(self.btn_add)
        
        form_layout.addStretch()

        right_panel = QGroupBox("Жеңілдік ережелері")
        list_layout = QVBoxLayout(right_panel)
        list_layout.setContentsMargins(15, 25, 15, 15)

        self.list_widget = QListWidget()
        self.list_widget.setFocusPolicy(Qt.NoFocus)
        list_layout.addWidget(self.list_widget)
        
        btn_del = QPushButton("Таңдалғанды жою")
        btn_del.setStyleSheet("color: #D32F2F; border: 1px solid #D32F2F; background: white; padding: 8px; border-radius: 4px;")
        btn_del.setCursor(Qt.PointingHandCursor)
        btn_del.clicked.connect(self.delete_rule)
        list_layout.addWidget(btn_del)

        content_layout.addWidget(left_panel, 40)
        content_layout.addWidget(right_panel, 60)

        main_layout.addWidget(content_widget)

        footer = QHBoxLayout()
        footer.setContentsMargins(20, 10, 20, 20)
        footer.addStretch()
        btn_close = QPushButton("Жабу")
        btn_close.setProperty("class", "btn-close")
        btn_close.clicked.connect(self.close)
        footer.addWidget(btn_close)
        main_layout.addLayout(footer)

        self.load_rules()

    def add_rule(self):
        name = self.inp_name.text().strip()
        val_str = self.inp_value.text().replace(",", ".")
        min_str = self.inp_min.text().replace(",", ".")
        desc = self.txt_desc.toPlainText()
        
        if not name or not val_str:
            QMessageBox.warning(self, "Қате", "Атауын және жеңілдік мөлшерін толтырыңыз!")
            return

        dtype = "percent" if self.combo_type.currentIndex() == 0 else "fixed"
        try:
            value = float(val_str)
            min_sum = float(min_str) if min_str else 0.0
        except ValueError:
            QMessageBox.warning(self, "Қате", "Сандар дұрыс емес!")
            return

        if self.db.add_discount(name, dtype, value, min_sum, desc):
            QMessageBox.information(self, "Сәтті", "Ереже қосылды!")
            self.inp_name.clear()
            self.inp_value.clear()
            self.txt_desc.clear()
            self.load_rules()
        else:
            QMessageBox.critical(self, "Қате", "ДҚ-ға сақтау мүмкін болмады")

    def load_rules(self):
        self.list_widget.clear()
        rules = self.db.get_all_discounts()
        
        if not rules:
            item = QListWidgetItem("Жеңілдік ережелері құрылмаған")
            item.setFlags(Qt.NoItemFlags)
            item.setTextAlignment(Qt.AlignCenter)
            self.list_widget.addItem(item)
            return

        for r in rules:
            r_id = r[0]
            name = r[1]
            r_type = r[2]
            
            val = float(r[3])
            min_s = float(r[4])
            
            type_str = "%" if r_type == "percent" else "тг"
            val_fmt = f"{val:.0f}" if val.is_integer() else f"{val:.2f}"
            min_fmt = f"{min_s:.0f}" if min_s.is_integer() else f"{min_s:.2f}"
            
            text = f"{name}\n"
            text += f"Жеңілдік: {val_fmt} {type_str}"
            if min_s > 0:
                text += f" ({min_fmt} тг-ден бастап)"
            
            item = QListWidgetItem(text)
            item.setData(Qt.UserRole, r_id)
            self.list_widget.addItem(item)

    def delete_rule(self):
        curr_item = self.list_widget.currentItem()
        if not curr_item or not curr_item.data(Qt.UserRole):
            QMessageBox.warning(self, "Назар аударыңыз", "Жою үшін ережені таңдаңыз")
            return
            
        r_id = curr_item.data(Qt.UserRole)
        confirm = QMessageBox.question(self, "Жою", "Бұл ережені жою керек пе?", QMessageBox.Yes | QMessageBox.No)
        
        if confirm == QMessageBox.Yes:
            if self.db.delete_discount(r_id):
                self.load_rules()