import os
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QFrame, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QAbstractItemView, QMessageBox, QWidget)
from PySide6.QtCore import Qt, QSize, QDate
from PySide6.QtGui import QColor, QFont, QTextDocument, QPageSize, QIcon
from PySide6.QtPrintSupport import QPrinter, QPrintDialog

GLOBAL_STYLE = """
    QWidget { color: black; font-family: 'Segoe UI'; font-size: 14px; }
    QDialog { background-color: #FFFFFF; }
    
    QFrame.card {
        background-color: white;
        border: 1px solid #E5E7EB;
        border-radius: 12px;
    }
    QFrame.card:hover {
        border: 2px solid #3B82F6;
        background-color: #F9FAFB;
    }

    QTableWidget {
        background-color: white;
        color: black;
        border: 1px solid #E5E7EB;
        gridline-color: #F3F4F6;
        font-size: 13px;
        selection-background-color: black;
        selection-color: white;
    }
    QHeaderView::section {
        background-color: #F9FAFB;
        color: black;
        border: none;
        border-bottom: 2px solid #E5E7EB;
        padding: 10px;
        font-weight: bold;
        text-align: left;
    }
    QTableWidget::item {
        padding: 5px;
        border-bottom: 1px solid #eee;
    }

    QTableWidget::item:selected {
        background-color: black;
        color: white;
    }
    
    QPushButton {
        border-radius: 6px;
        padding: 8px 15px;
        font-weight: bold;
        color: black;
        border: 1px solid #D1D5DB;
        background-color: white;
    }
    QPushButton:hover { background-color: #F3F4F6; }

    QPushButton.green-btn {
        background-color: #10B981;
        color: white;
        border: none;
    }
    QPushButton.green-btn:hover { background-color: #059669; }
    
    QPushButton.gray-btn {
        background-color: white;
        border: 1px solid #D1D5DB;
        color: black;
    }
"""

class ReceiptHistoryWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Чек басу")
        self.resize(900, 600)
        self.db = db
        self.setStyleSheet(GLOBAL_STYLE)
        
        layout = QVBoxLayout(self)
        
        header = QHBoxLayout()
        title = QLabel("Басып шығарылған чектер тарихы") 
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: black;")
        header.addWidget(title)
        header.addStretch()
        btn_close = QPushButton("✕")
        btn_close.setFixedSize(30, 30)
        btn_close.setStyleSheet("border: none; font-size: 16px;")
        btn_close.clicked.connect(self.close)
        header.addWidget(btn_close)
        layout.addLayout(header)

        self.table = QTableWidget()
        cols = ["ID", "Күні", "Сомасы", "Төлем түрі"]
        self.table.setColumnCount(len(cols))
        self.table.setHorizontalHeaderLabels(cols)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)
        
        btn_layout = QHBoxLayout()
        btn_print = QPushButton("🖨 Басу")
        btn_print.setProperty("class", "green-btn")
        btn_print.clicked.connect(self.print_selected_receipt)
        
        btn_cancel = QPushButton("Болдырмау")
        btn_cancel.clicked.connect(self.close)
        
        btn_layout.addStretch()
        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_print)
        layout.addLayout(btn_layout)
        
        self.load_data()

    def load_data(self):
        sales = self.db.get_last_sales() 
        self.table.setRowCount(0)
        for row, sale in enumerate(sales):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(sale[0])))
            self.table.setItem(row, 1, QTableWidgetItem(str(sale[2]))) 
            self.table.setItem(row, 2, QTableWidgetItem(f"{sale[3]:.2f}")) 
            self.table.setItem(row, 3, QTableWidgetItem(str(sale[4]))) 

    def print_selected_receipt(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Қате", "Басу үшін чекті таңдаңыз")
            return
        
        sale_id = self.table.item(row, 0).text()
        items = self.db.get_sale_details(sale_id)
        
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: 'Arial', sans-serif; font-size: 12pt; }}
                h2, h3 {{ text-align: center; margin: 0; padding: 5px; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
                th {{ border-bottom: 2px dashed black; padding: 5px; text-align: left; }}
                td {{ padding: 5px; border-bottom: 1px dotted #ccc; }}
                .right {{ text-align: right; }}
                .line {{ border-bottom: 2px dashed black; margin: 10px 0; }}
            </style>
        </head>
        <body>
            <h2>MarketFlow POS</h2>
            <h3>Чек №{sale_id}</h3>
            <div class="line"></div>
            <table>
                <tr>
                    <th>Тауар</th>
                    <th class="right">Саны</th>
                    <th class="right">Сомасы</th>
                </tr>
        """
        total = 0
        for item in items:
            name = item[0]; qty = item[2]; price = item[3] 
            summ = qty * price
            total += summ
            html += f"<tr><td>{name}</td><td class='right'>{qty}</td><td class='right'>{summ:.2f}</td></tr>"
            
        html += f"""
            </table>
            <div class="line"></div>
            <h2 style='text-align: right;'>БАРЛЫҒЫ: {total:.2f} ₸</h2>
        </body>
        </html>
        """
        
        printer = QPrinter(QPrinter.HighResolution)
        dialog = QPrintDialog(printer, self)
        if dialog.exec() == QPrintDialog.Accepted:
            doc = QTextDocument()
            doc.setHtml(html)
            doc.print_(printer)


class PrintSelectionWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Басу")
        self.resize(500, 350) 
        self.db = db
        self.setStyleSheet(GLOBAL_STYLE)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        
        lbl_title = QLabel("Басу")
        lbl_title.setStyleSheet("font-size: 24px; font-weight: bold; color: black; margin-bottom: 20px;")
        layout.addWidget(lbl_title, alignment=Qt.AlignCenter)
        
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(30)
        cards_layout.setAlignment(Qt.AlignCenter)
        
        self.card_receipts = self.create_card(
            "🖨", "Чек басу", "Басып шығарылған чектер тарихы", 
            "#EFF6FF", "#3B82F6"
        )
        self.card_receipts.mousePressEvent = self.open_receipts
        
        cards_layout.addWidget(self.card_receipts)
        
        layout.addLayout(cards_layout)
        layout.addStretch()
        
        btn_cancel = QPushButton("Жабу")
        btn_cancel.setFixedSize(120, 40)
        btn_cancel.clicked.connect(self.close)
        layout.addWidget(btn_cancel, alignment=Qt.AlignCenter)

    def create_card(self, icon, title, subtitle, bg_color, icon_color):
        frame = QFrame()
        frame.setProperty("class", "card")
        frame.setCursor(Qt.PointingHandCursor)
        frame.setFixedSize(300, 180) 
        
        l = QVBoxLayout(frame)
        l.setAlignment(Qt.AlignCenter)
        l.setSpacing(10)
        
        icon_bg = QLabel(icon)
        icon_bg.setFixedSize(70, 70)
        icon_bg.setAlignment(Qt.AlignCenter)
        icon_bg.setStyleSheet(f"background-color: {bg_color}; color: {icon_color}; font-size: 35px; border-radius: 35px;")
        
        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("font-size: 18px; font-weight: bold; color: black;")
        
        lbl_sub = QLabel(subtitle)
        lbl_sub.setStyleSheet("font-size: 12px; color: #6B7280; text-align: center;")
        lbl_sub.setWordWrap(True)
        lbl_sub.setAlignment(Qt.AlignCenter)
        
        l.addWidget(icon_bg)
        l.addWidget(lbl_title)
        l.addWidget(lbl_sub)
        return frame

    def open_receipts(self, event):
        window = ReceiptHistoryWindow(self.db, self)
        window.exec()