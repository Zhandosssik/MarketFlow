import os
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QFrame, QScrollArea, QWidget, 
                               QInputDialog, QMessageBox)
from PySide6.QtCore import Qt, QTimer, QDateTime
from PySide6.QtGui import QFont, QColor

class CurrencyRateWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Валюта бағамы")
        self.resize(700, 650)
        self.db = db

        self.setStyleSheet("""
            QDialog { background-color: white; }
            QLabel { font-family: 'Segoe UI'; color: black; }
            
            QScrollArea { border: none; background-color: transparent; }
            QWidget#scroll_content { background-color: white; }

            QFrame.currency-card {
                background-color: white;
                border: 1px solid #E5E7EB;
                border-radius: 12px;
            }
            QFrame.currency-card:hover {
                border: 1px solid #D97706; 
            }

            QPushButton.btn-orange {
                background-color: #D97706; 
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 15px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton.btn-orange:hover { background-color: #B45309; }

            QPushButton.btn-gray {
                background-color: #6B7280;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton.btn-gray:hover { background-color: #4B5563; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        header = QHBoxLayout()
        
        lbl_icon = QLabel("💱") 
        lbl_icon.setStyleSheet("font-size: 24px; color: #D97706;")
        
        title = QLabel("Валюта бағамы")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        
        btn_close_x = QPushButton("✕")
        btn_close_x.setFixedSize(30, 30)
        btn_close_x.clicked.connect(self.close)
        btn_close_x.setStyleSheet("border: none; font-size: 18px; color: #999;")

        header.addWidget(lbl_icon)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(btn_close_x)
        layout.addLayout(header)

        top_bar = QHBoxLayout()
        
        self.lbl_update_time = QLabel("Соңғы жаңарту: ...")
        self.lbl_update_time.setStyleSheet("color: #666; font-size: 13px;")
        
        btn_refresh = QPushButton("↻ Жаңарту")
        btn_refresh.setProperty("class", "btn-orange")
        btn_refresh.setCursor(Qt.PointingHandCursor)
        btn_refresh.clicked.connect(self.load_data)

        top_bar.addWidget(self.lbl_update_time)
        top_bar.addStretch()
        top_bar.addWidget(btn_refresh)
        layout.addLayout(top_bar)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        
        self.scroll_content = QWidget()
        self.scroll_content.setObjectName("scroll_content")
        self.cards_layout = QVBoxLayout(self.scroll_content)
        self.cards_layout.setSpacing(15)
        self.cards_layout.setContentsMargins(5, 5, 5, 5)
        
        scroll.setWidget(self.scroll_content)
        layout.addWidget(scroll)

        info_frame = QFrame()
        info_frame.setStyleSheet("""
            background-color: #EFF6FF; 
            border: 1px solid #BFDBFE; 
            border-radius: 8px;
        """)
        info_layout = QVBoxLayout(info_frame)
        info_layout.setContentsMargins(15, 15, 15, 15)
        
        lbl_info_title = QLabel("Ақпарат:")
        lbl_info_title.setStyleSheet("font-weight: bold; color: #1E40AF; margin-bottom: 5px;")
        
        info_text = QLabel(
            "• Валюта бағамдары теңгемен (тг) көрсетілген\n"
            "• Бағамды жаңарту үшін 'Өзгерту' түймесін басыңыз\n"
            "• Өзгерістер автоматты түрде сақталады"
        )
        info_text.setStyleSheet("color: #1E3A8A; font-size: 12px; line-height: 18px;")
        
        info_layout.addWidget(lbl_info_title)
        info_layout.addWidget(info_text)
        layout.addWidget(info_frame)

        footer = QHBoxLayout()
        footer.addStretch()
        btn_close = QPushButton("Жабу")
        btn_close.setProperty("class", "btn-gray")
        btn_close.clicked.connect(self.close)
        footer.addWidget(btn_close)
        layout.addLayout(footer)

        self.load_data()

    def load_data(self):
        while self.cards_layout.count():
            child = self.cards_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        rates = self.db.get_currency_rates()
        last_upd = ""
        
        for row in rates:
            code, name, rate, diff, date = row
            self.create_card(code, name, rate, diff)
            last_upd = date

        if last_upd:
            dt = QDateTime.fromString(str(last_upd), "yyyy-MM-dd HH:mm:ss.zzzzzz")
            if not dt.isValid():
                 self.lbl_update_time.setText(f"Соңғы жаңарту: {str(last_upd)[:19]}")
            else:
                 self.lbl_update_time.setText(f"Соңғы жаңарту: {dt.toString('dd.MM.yyyy HH:mm')}")
        else:
             self.lbl_update_time.setText(f"Соңғы жаңарту: {QDateTime.currentDateTime().toString('dd.MM.yyyy HH:mm')}")

        self.cards_layout.addStretch()

    def create_card(self, code, name, rate, diff):
        frame = QFrame()
        frame.setProperty("class", "currency-card")
        frame.setFixedHeight(90)
        
        h_layout = QHBoxLayout(frame)
        h_layout.setContentsMargins(20, 15, 20, 15)
        h_layout.setSpacing(15)

        icon_lbl = QLabel(self.get_symbol(code))
        icon_lbl.setFixedSize(50, 50)
        icon_lbl.setAlignment(Qt.AlignCenter)
        
        bg_color = "#ECFDF5"
        text_color = "#059669"
        if code == "EUR": bg_color, text_color = "#EFF6FF", "#2563EB"
        elif code == "RUB": bg_color, text_color = "#F3E8FF", "#7C3AED"
        elif code == "CNY": bg_color, text_color = "#FEF2F2", "#DC2626"
        
        icon_lbl.setStyleSheet(f"""
            background-color: {bg_color}; 
            color: {text_color}; 
            font-size: 24px; 
            border-radius: 25px; 
            font-weight: bold;
        """)
        
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)
        lbl_name = QLabel(name)
        lbl_name.setStyleSheet("font-size: 16px; font-weight: bold;")
        lbl_code = QLabel(code)
        lbl_code.setStyleSheet("font-size: 13px; color: #6B7280;")
        text_layout.addWidget(lbl_name)
        text_layout.addWidget(lbl_code)
        text_layout.setAlignment(Qt.AlignVCenter)

        rate_layout = QVBoxLayout()
        rate_layout.setSpacing(2)
        rate_layout.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        
        lbl_rate = QLabel(f"{rate:.2f} тг")
        lbl_rate.setStyleSheet("font-size: 20px; font-weight: bold;")
        lbl_rate.setAlignment(Qt.AlignRight)
        
        diff_val = float(diff)
        diff_str = f"+{diff_val:.2f}" if diff_val > 0 else f"{diff_val:.2f}"
        diff_color = "#10B981" if diff_val >= 0 else "#EF4444"
        
        lbl_diff = QLabel(f"{diff_str} ({(diff_val/float(rate)*100):.2f}%)")
        lbl_diff.setStyleSheet(f"color: {diff_color}; font-size: 12px; font-weight: bold;")
        lbl_diff.setAlignment(Qt.AlignRight)
        
        rate_layout.addWidget(lbl_rate)
        rate_layout.addWidget(lbl_diff)

        btn_edit = QPushButton("Өзгерту")
        btn_edit.setProperty("class", "btn-orange")
        btn_edit.setCursor(Qt.PointingHandCursor)
        btn_edit.clicked.connect(lambda: self.edit_rate(code, rate))

        h_layout.addWidget(icon_lbl)
        h_layout.addLayout(text_layout)
        h_layout.addStretch()
        h_layout.addLayout(rate_layout)
        h_layout.addSpacing(15)
        h_layout.addWidget(btn_edit)

        self.cards_layout.addWidget(frame)

    def get_symbol(self, code):
        if code == "USD": return "$"
        if code == "EUR": return "€"
        if code == "RUB": return "₽"
        if code == "CNY": return "¥"
        return "?"

    def edit_rate(self, code, current_rate):
        new_rate, ok = QInputDialog.getDouble(
            self, 
            f"{code} бағамын өзгерту", 
            "Жаңа бағамды енгізіңіз (тг):", 
            float(current_rate), 
            0, 10000, 2
        )
        
        if ok:
            if self.db.update_currency_rate(code, new_rate):
                self.load_data()
            else:
                QMessageBox.warning(self, "Қате", "Бағамды жаңарту мүмкін болмады")