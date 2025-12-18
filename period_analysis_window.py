import os
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QFrame, QComboBox, QDateEdit, 
                               QSpinBox, QWidget, QScrollArea, QGroupBox)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QIcon

GLOBAL_STYLE = """
    QWidget {
        color: black;
        font-family: 'Segoe UI';
    }
    QDialog { background-color: #F5F6FA; }
    
    QFrame.card {
        background-color: white;
        border-radius: 8px;
        border: 1px solid #E5E7EB;
    }
    
    QGroupBox {
        font-weight: bold;
        border: 1px solid #D1D5DB;
        border-radius: 6px;
        margin-top: 20px;
        background-color: white;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 5px;
    }

    QLineEdit, QSpinBox, QDateEdit, QComboBox {
        background-color: white;
        color: black;
        border: 1px solid #D1D5DB;
        border-radius: 4px;
        padding: 5px;
        min-height: 25px;
    }
    QComboBox QAbstractItemView {
        background-color: white;
        color: black;
        selection-background-color: #E5E7EB;
        selection-color: black;
    }

    QPushButton.blue-btn {
        background-color: #3B82F6;
        color: white; 
        border: none;
        border-radius: 6px;
        font-weight: bold;
        padding: 10px;
    }
    QPushButton.blue-btn:hover { background-color: #2563EB; }
    
    QLabel.section-title { font-weight: bold; font-size: 14px; }
    QLabel.money-val { font-weight: bold; font-size: 16px; }
"""

class PeriodAnalysisWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Кезеңдік талдау")
        self.resize(900, 850)
        self.db = db
        self.setStyleSheet(GLOBAL_STYLE)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        group_filter = QGroupBox("Кезеңді таңдау")
        gf_layout = QVBoxLayout(group_filter)
        gf_layout.setContentsMargins(15, 25, 15, 15)
        gf_layout.setSpacing(15)

        row1 = QHBoxLayout()
        
        self.spin_year = QSpinBox()
        self.spin_year.setRange(2000, 2100)
        self.spin_year.setValue(QDate.currentDate().year())
        
        self.combo_month = QComboBox()
        months = ["Бүкіл жыл", "Қаңтар", "Ақпан", "Наурыз", "Сәуір", "Мамыр", "Маусым", 
                  "Шілде", "Тамыз", "Қыркүйек", "Қазан", "Қараша", "Желтоқсан"]
        self.combo_month.addItems(months)
        
        row1.addWidget(QLabel("Жыл"))
        row1.addWidget(self.spin_year)
        row1.addSpacing(20)
        row1.addWidget(QLabel("Ай (қосымша)"))
        row1.addWidget(self.combo_month)
        gf_layout.addLayout(row1)

        gf_layout.addWidget(QLabel("немесе"), alignment=Qt.AlignCenter)
        
        row2 = QHBoxLayout()
        self.date_start = QDateEdit()
        self.date_start.setCalendarPopup(True)
        self.date_start.setDate(QDate.currentDate().addMonths(-1)) 
        
        self.date_end = QDateEdit()
        self.date_end.setCalendarPopup(True)
        self.date_end.setDate(QDate.currentDate())

        row2.addWidget(QLabel("Басталу күні"))
        row2.addWidget(self.date_start)
        row2.addSpacing(20)
        row2.addWidget(QLabel("Аяқталу күні"))
        row2.addWidget(self.date_end)
        gf_layout.addLayout(row2)

        self.btn_calc = QPushButton("Көрсеткіштерді есептеу")
        self.btn_calc.setProperty("class", "blue-btn")
        self.btn_calc.setCursor(Qt.PointingHandCursor)
        self.btn_calc.clicked.connect(self.calculate)
        gf_layout.addWidget(self.btn_calc)

        main_layout.addWidget(group_filter)

        self.lbl_period_info = QLabel("Кезең: Таңдалмаған")
        self.lbl_period_info.setStyleSheet("background-color: #EBF5FF; border: 1px solid #BFDBFE; border-radius: 4px; padding: 10px; font-weight: bold; color: black;")
        main_layout.addWidget(self.lbl_period_info)

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(15)
        
        self.card_income = self.create_top_card("Жалпы кіріс", "0,00 тг", "💲", "#ECFDF5", "#059669")
        self.card_profit = self.create_top_card("Тауар пайдасы", "0,00 тг", "📈", "#EFF6FF", "#2563EB")
        self.card_expense = self.create_top_card("Шығындар", "0,00 тг", "📦", "#FEF2F2", "#DC2626")
        
        cards_layout.addWidget(self.card_income)
        cards_layout.addWidget(self.card_profit)
        cards_layout.addWidget(self.card_expense)
        main_layout.addLayout(cards_layout)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(10)
        scroll_layout.setContentsMargins(0, 0, 0, 0)

        self.row_incoming = self.create_detail_row("Тауар кірісі", "🟣", 0, 0)
        scroll_layout.addWidget(self.row_incoming)

        self.row_sales = self.create_detail_row("Сату", "🛒", 0, 0)
        scroll_layout.addWidget(self.row_sales)

        self.row_returns = self.create_detail_row("Қайтару", "↩️", 0, 0)
        scroll_layout.addWidget(self.row_returns)
        
        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)

        footer_frame = QFrame()
        footer_frame.setStyleSheet("background-color: white; border: 1px solid #3B82F6; border-radius: 8px;")
        f_layout = QVBoxLayout(footer_frame)
        f_layout.setContentsMargins(20, 15, 20, 15)
        f_layout.setSpacing(5)

        self.lbl_res_income = self.create_footer_row(f_layout, "Жалпы кіріс:", "0,00 тг")
        self.lbl_res_profit = self.create_footer_row(f_layout, "Тауар пайдасы:", "0,00 тг")
        self.lbl_res_expense = self.create_footer_row(f_layout, "Шығындар:", "0,00 тг", is_red=True)
        
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background-color: #E5E7EB;")
        f_layout.addWidget(line)
        
        self.lbl_res_net = self.create_footer_row(f_layout, "Таза пайда:", "0,00 тг", is_bold=True)

        main_layout.addWidget(footer_frame)
        
        btn_close = QPushButton("Жабу")
        btn_close.setFixedSize(100, 35)
        btn_close.setStyleSheet("background-color: white; border: 1px solid #D1D5DB; border-radius: 4px; color: black;")
        btn_close.clicked.connect(self.close)
        main_layout.addWidget(btn_close, alignment=Qt.AlignRight)

    def create_top_card(self, title, val, icon, bg_color, border_color):
        frame = QFrame()
        frame.setStyleSheet(f"background-color: {bg_color}; border: 1px solid {border_color}; border-radius: 8px;")
        lay = QVBoxLayout(frame)
        
        h = QHBoxLayout()
        ico = QLabel(icon)
        ico.setStyleSheet("font-size: 18px; border: none; background: transparent;")
        
        tit = QLabel(title)
        tit.setStyleSheet("color: #374151; font-size: 13px; border: none; background: transparent;")
        
        h.addWidget(ico)
        h.addWidget(tit)
        h.addStretch()
        lay.addLayout(h)
        
        val_lbl = QLabel(val)
        val_lbl.setStyleSheet("color: black; font-size: 20px; font-weight: bold; border: none; background: transparent;")
        lay.addWidget(val_lbl)
        
        frame.value_label = val_lbl 
        return frame

    def create_detail_row(self, title, icon, qty, total):
        frame = QFrame()
        frame.setStyleSheet("background-color: white; border: 1px solid #E5E7EB; border-radius: 8px;")
        frame.setFixedHeight(80)
        lay = QVBoxLayout(frame)
        
        h_top = QHBoxLayout()
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet("border: none; font-size: 14px;")
        tit_lbl = QLabel(title)
        tit_lbl.setStyleSheet("font-weight: bold; color: black; border: none;")
        h_top.addWidget(icon_lbl)
        h_top.addWidget(tit_lbl)
        h_top.addStretch()
        lay.addLayout(h_top)
        
        h_bot = QHBoxLayout()
        
        q_lbl = QLabel("Саны")
        q_lbl.setStyleSheet("color: #6B7280; font-size: 12px; border: none;")
        q_val = QLabel(f"{qty:.2f} дана")
        q_val.setStyleSheet("color: black; font-weight: bold; border: none;")
        
        s_lbl = QLabel("Сомасы")
        s_lbl.setStyleSheet("color: #6B7280; font-size: 12px; border: none;")
        s_val = QLabel(f"{total:,.2f} тг".replace(",", " "))
        s_val.setStyleSheet("color: #6366F1; font-weight: bold; border: none;")
        
        v1 = QVBoxLayout()
        v1.addWidget(q_lbl)
        v1.addWidget(q_val)
        
        v2 = QVBoxLayout()
        v2.addWidget(s_lbl)
        v2.addWidget(s_val)
        
        h_bot.addLayout(v1)
        h_bot.addStretch()
        h_bot.addLayout(v2)
        
        lay.addLayout(h_bot)
        
        frame.q_val = q_val
        frame.s_val = s_val
        return frame

    def create_footer_row(self, layout, title, val, is_red=False, is_bold=False):
        row = QHBoxLayout()
        t = QLabel(title)
        t.setStyleSheet("color: black; border: none;")
        
        v = QLabel(val)
        style = "color: black; border: none;"
        if is_red: style = "color: #DC2626; border: none;"
        if is_bold: style += " font-weight: bold; font-size: 16px;"
        v.setStyleSheet(style)
        
        row.addWidget(t)
        row.addStretch()
        row.addWidget(v)
        layout.addLayout(row)
        return v

    def calculate(self):
        if self.combo_month.currentIndex() == 0:
            d_start = self.date_start.date().toString("yyyy-MM-dd")
            d_end = self.date_end.date().toString("yyyy-MM-dd")
            period_str = f"{d_start} - {d_end}"
        else:
            year = self.spin_year.value()
            month = self.combo_month.currentIndex()
            start = QDate(year, month, 1)
            end = QDate(year, month, start.daysInMonth())
            
            d_start = start.toString("yyyy-MM-dd")
            d_end = end.toString("yyyy-MM-dd")
            period_str = f"{self.combo_month.currentText()} {year}"

        self.lbl_period_info.setText(f"Кезең: {period_str}")

        stats = self.db.get_period_stats(d_start, d_end + " 23:59:59")
        
        self.update_ui(stats)

    def update_ui(self, stats):
        def fmt(val):
            if val is None: val = 0
            return f"{float(val):,.2f} тг".replace(",", " ")

        income = float(stats['income_sum'] or 0)
        profit = float(stats['profit_sum'] or 0)
        expense = float(stats['expenses_sum'] or 0)
        
        inc_qty = float(stats['inc_qty'] or 0)
        inc_sum = float(stats['inc_sum'] or 0)
        
        sale_qty = float(stats['sale_qty'] or 0)
        sale_sum = float(stats['sale_sum'] or 0)
        
        ret_qty = float(stats['ret_qty'] or 0)
        ret_sum = float(stats['ret_sum'] or 0)

        self.card_income.value_label.setText(fmt(income))
        self.card_profit.value_label.setText(fmt(profit))
        self.card_expense.value_label.setText(fmt(expense))
        
        self.row_incoming.q_val.setText(f"{inc_qty:.2f} дана")
        self.row_incoming.s_val.setText(fmt(inc_sum))
        
        self.row_sales.q_val.setText(f"{sale_qty:.2f} дана")
        self.row_sales.s_val.setText(fmt(sale_sum))
        
        self.row_returns.q_val.setText(f"{ret_qty:.2f} дана")
        self.row_returns.s_val.setText(fmt(ret_sum))
        
        self.lbl_res_income.setText(fmt(income))
        self.lbl_res_profit.setText(fmt(profit))
        self.lbl_res_expense.setText(fmt(expense))
        
        net_profit = profit - expense
        self.lbl_res_net.setText(fmt(net_profit))