import os
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QFrame, QComboBox, QDateEdit, 
                               QSpinBox, QWidget, QTableWidget, QTableWidgetItem,
                               QHeaderView, QGroupBox, QAbstractItemView)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor, QFont

GLOBAL_STYLE = """
    QWidget {
        color: black;
        font-family: 'Segoe UI';
    }
    QDialog { background-color: #FFFFFF; }
    
    QGroupBox {
        font-weight: bold;
        border: 1px solid #E5E7EB;
        border-radius: 8px;
        margin-top: 10px;
        background-color: #FAFAFA;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 5px;
        color: #374151;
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

    QPushButton.yellow-btn {
        background-color: #D97706; 
        color: white;
        border: none;
        border-radius: 6px;
        font-weight: bold;
        padding: 10px;
        font-size: 14px;
    }
    QPushButton.yellow-btn:hover { background-color: #B45309; }
    
    QTableWidget {
        background-color: white;
        color: black;
        border: 1px solid #E5E7EB;
        gridline-color: #F3F4F6;
    }
    QHeaderView::section {
        background-color: #F9FAFB;
        color: black;
        border: none;
        border-bottom: 2px solid #E5E7EB;
        padding: 8px;
        font-weight: bold;
    }
"""

class SumPeriodWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Кезеңдегі тауар сомасы")
        self.resize(1100, 750)
        self.db = db
        self.setStyleSheet(GLOBAL_STYLE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        lbl_title = QLabel("📦 Кезеңдегі тауар сомасы")
        lbl_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #D97706;")
        layout.addWidget(lbl_title)

        filter_group = QGroupBox(" Сүзгілер")
        f_layout = QVBoxLayout(filter_group)
        f_layout.setSpacing(15)

        row1 = QHBoxLayout()
        
        self.spin_year = QSpinBox()
        self.spin_year.setRange(2000, 2100)
        self.spin_year.setValue(QDate.currentDate().year())
        self.spin_year.valueChanged.connect(self.update_dates_from_month)
        
        self.combo_month = QComboBox()
        self.combo_month.addItems(["Бүкіл жыл", "Қаңтар", "Ақпан", "Наурыз", "Сәуір", "Мамыр", "Маусым", 
                                   "Шілде", "Тамыз", "Қыркүйек", "Қазан", "Қараша", "Желтоқсан"])
        self.combo_month.currentIndexChanged.connect(self.update_dates_from_month)
        
        self.date_start = QDateEdit()
        self.date_start.setCalendarPopup(True)
        self.date_start.setDate(QDate.currentDate().addMonths(-1))
        
        self.date_end = QDateEdit()
        self.date_end.setCalendarPopup(True)
        self.date_end.setDate(QDate.currentDate())

        v1 = QVBoxLayout(); v1.addWidget(QLabel("Жыл")); v1.addWidget(self.spin_year)
        v2 = QVBoxLayout(); v2.addWidget(QLabel("Ай (қосымша)")); v2.addWidget(self.combo_month)
        v3 = QVBoxLayout(); v3.addWidget(QLabel("Басталу күні")); v3.addWidget(self.date_start)
        v4 = QVBoxLayout(); v4.addWidget(QLabel("Аяқталу күні")); v4.addWidget(self.date_end)

        row1.addLayout(v1); row1.addLayout(v2); row1.addLayout(v3); row1.addLayout(v4)
        f_layout.addLayout(row1)

        row2 = QVBoxLayout()
        row2.addWidget(QLabel("Жеткізуші"))
        self.combo_supplier = QComboBox()
        self.combo_supplier.addItem("Барлық жеткізушілер")
        self.combo_supplier.addItems(self.db.get_all_suppliers_names()) 
        row2.addWidget(self.combo_supplier)
        f_layout.addLayout(row2)

        self.btn_show = QPushButton("Тауарларды көрсету")
        self.btn_show.setProperty("class", "yellow-btn")
        self.btn_show.setCursor(Qt.PointingHandCursor)
        self.btn_show.clicked.connect(self.load_data)
        f_layout.addWidget(self.btn_show)

        layout.addWidget(filter_group)

        self.info_frame = QFrame()
        self.info_frame.setStyleSheet("background-color: #FFFBEB; border: 1px solid #FCD34D; border-radius: 6px;")
        self.info_frame.setFixedHeight(40)
        i_layout = QHBoxLayout(self.info_frame)
        i_layout.setContentsMargins(10, 0, 10, 0)
        
        self.lbl_period_text = QLabel("Кезең: -")
        self.lbl_period_text.setStyleSheet("color: black; font-weight: bold;")
        
        self.lbl_found_count = QLabel("Табылған тауарлар: 0")
        self.lbl_found_count.setStyleSheet("color: #4B5563;")

        i_layout.addWidget(self.lbl_period_text)
        i_layout.addStretch()
        i_layout.addWidget(self.lbl_found_count)
        
        layout.addWidget(self.info_frame)

        self.table = QTableWidget()
        columns = ["Күні", "Тауар атауы", "Артикул", "Штрих-код", "Саны", "Бағасы", "Сомасы", "Жеткізуші"]
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.Stretch) 
        
        layout.addWidget(self.table)

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)

        self.card_pos = self.create_summary_card("Барлық позициялар", "0", "#EFF6FF", "#3B82F6")
        
        self.card_qty = self.create_summary_card("Жалпы саны", "0,00 дана", "#ECFDF5", "#10B981")
        
        self.card_sum = self.create_summary_card("Жалпы сомасы", "0,00 тг", "#FFFBEB", "#D97706")

        cards_layout.addWidget(self.card_pos)
        cards_layout.addWidget(self.card_qty)
        cards_layout.addWidget(self.card_sum)
        
        layout.addLayout(cards_layout)

        btn_close = QPushButton("Жабу")
        btn_close.setFixedSize(100, 35)
        btn_close.setStyleSheet("border: 1px solid #D1D5DB; border-radius: 4px; background: white; color: black;")
        btn_close.clicked.connect(self.close)
        layout.addWidget(btn_close, alignment=Qt.AlignRight)

    def create_summary_card(self, title, value, bg_color, text_color):
        frame = QFrame()
        frame.setStyleSheet(f"background-color: {bg_color}; border: 1px solid {text_color}; border-radius: 8px;")
        frame.setFixedHeight(80)
        
        l = QVBoxLayout(frame)
        l.setContentsMargins(15, 10, 15, 10)
        
        t_lbl = QLabel(title)
        t_lbl.setStyleSheet("color: #6B7280; font-size: 12px; border: none;")
        
        v_lbl = QLabel(value)
        v_lbl.setStyleSheet(f"color: {text_color}; font-size: 20px; font-weight: bold; border: none;")
        
        l.addWidget(t_lbl)
        l.addWidget(v_lbl)
        
        frame.value_label = v_lbl 
        return frame

    def update_dates_from_month(self):
        year = self.spin_year.value()
        idx = self.combo_month.currentIndex()
        
        if idx == 0: 
            self.date_start.setDate(QDate(year, 1, 1))
            self.date_end.setDate(QDate(year, 12, 31))
        else:
            start = QDate(year, idx, 1)
            end = QDate(year, idx, start.daysInMonth())
            self.date_start.setDate(start)
            self.date_end.setDate(end)

    def load_data(self):
        d_start = self.date_start.date().toString("yyyy-MM-dd")
        d_end = self.date_end.date().toString("yyyy-MM-dd")
        supplier = self.combo_supplier.currentText()
        
        self.lbl_period_text.setText(f"📅 Кезең: {d_start} — {d_end}")
        
        rows = self.db.get_goods_by_period(d_start, d_end + " 23:59:59", supplier)
        
        self.table.setRowCount(0)
        
        total_qty = 0
        total_sum = 0
        
        for r_idx, row in enumerate(rows):
            date_created = str(row[0])[:10] 
            name = str(row[1])
            art = str(row[2]) if row[2] else "—"
            bar = str(row[3])
            qty = float(row[4])
            price = float(row[5])
            s_sum = float(row[6])
            sup_name = str(row[7])
            
            total_qty += qty
            total_sum += s_sum
            
            self.table.insertRow(r_idx)
            self.table.setItem(r_idx, 0, QTableWidgetItem(date_created))
            self.table.setItem(r_idx, 1, QTableWidgetItem(name))
            self.table.setItem(r_idx, 2, QTableWidgetItem(art))
            self.table.setItem(r_idx, 3, QTableWidgetItem(bar))
            self.table.setItem(r_idx, 4, QTableWidgetItem(f"{qty:.0f} дана"))
            self.table.setItem(r_idx, 5, QTableWidgetItem(f"{price:.0f} тг"))
            self.table.setItem(r_idx, 6, QTableWidgetItem(f"{s_sum:,.2f} тг".replace(",", " ")))
            self.table.setItem(r_idx, 7, QTableWidgetItem(sup_name))

        last_row = self.table.rowCount()
        self.table.insertRow(last_row)
        
        item_total = QTableWidgetItem("Барлығы:")
        item_total.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        item_total.setFont(QFont("Segoe UI", 9, QFont.Bold))
        self.table.setItem(last_row, 3, item_total) 
        
        item_qty = QTableWidgetItem(f"{total_qty:,.2f} дана")
        item_qty.setFont(QFont("Segoe UI", 9, QFont.Bold))
        self.table.setItem(last_row, 4, item_qty)
        
        item_sum = QTableWidgetItem(f"{total_sum:,.2f} тг".replace(",", " "))
        item_sum.setFont(QFont("Segoe UI", 9, QFont.Bold))
        self.table.setItem(last_row, 6, item_sum)
        
        for c in range(self.table.columnCount()):
            it = self.table.item(last_row, c)
            if it: it.setBackground(QColor("#FFFBEB"))

        self.lbl_found_count.setText(f"Табылған тауарлар: {len(rows)}")
        
        self.card_pos.value_label.setText(str(len(rows)))
        self.card_qty.value_label.setText(f"{total_qty:,.2f} дана")
        self.card_sum.value_label.setText(f"{total_sum:,.2f} тг".replace(",", " "))