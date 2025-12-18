from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QTableWidget, QTableWidgetItem, QPushButton, 
                               QFrame, QHeaderView, QWidget, QMessageBox)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont, QColor, QTextDocument, QPageSize
from PySide6.QtPrintSupport import QPrinter, QPrintDialog

class ProductReportWindow(QDialog):
    def __init__(self, db, date_obj, parent=None):
        super().__init__(parent)
        self.db = db
        self.report_date = date_obj
        self.setWindowFlags(Qt.FramelessWindowHint) 
        self.resize(900, 600)
        self.setStyleSheet("background-color: #FFFFFF; font-family: 'Segoe UI';")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        header = QFrame()
        header.setStyleSheet("background-color: #4462FF; border-top-left-radius: 8px; border-top-right-radius: 8px;")
        header.setFixedHeight(50)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 0, 10, 0)

        title = QLabel(f"📄 {self.report_date.toString('dd.MM.yyyy')} күнгі тауар есебі")
        title.setStyleSheet("color: white; font-size: 16px; font-weight: 500; border: none;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()

        btn_close_x = QPushButton("✕")
        btn_close_x.setFixedSize(30, 30)
        btn_close_x.clicked.connect(self.close)
        btn_close_x.setStyleSheet("""
            QPushButton { color: white; font-size: 18px; border: none; background: transparent; }
            QPushButton:hover { color: #FFCDD2; }
        """)
        header_layout.addWidget(btn_close_x)
        
        main_layout.addWidget(header)

        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(20)

        info_frame = QFrame()
        info_frame.setStyleSheet("background-color: #F8F9FA; border-radius: 6px;")
        info_frame.setFixedHeight(80)
        info_layout = QHBoxLayout(info_frame)
        info_layout.setContentsMargins(20, 10, 20, 10)

        v_info = QVBoxLayout()
        lbl_info_head = QLabel("Сату туралы ақпарат")
        lbl_info_head.setStyleSheet("font-size: 16px; color: #333; border: none;")
        self.lbl_date_str = self.report_date.toString('dd.MM.yyyy')
        lbl_date = QLabel(f"Күні: <b>{self.lbl_date_str}</b>")
        lbl_date.setStyleSheet("font-size: 14px; color: #555; border: none;")
        v_info.addWidget(lbl_info_head)
        v_info.addWidget(lbl_date)
        info_layout.addLayout(v_info)

        info_layout.addStretch()

        self.lbl_count = QLabel("Сатылым саны: 0")
        self.lbl_count.setStyleSheet("font-size: 14px; color: #555; border: none;")
        info_layout.addWidget(self.lbl_count)

        content_layout.addWidget(info_frame)

        self.table = QTableWidget()
        columns = ["№", "Уақыт", "Атауы", "Артикул", "Саны", "Бағасы", "Жеңілдік", "Сомасы"]
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        
        self.table.setStyleSheet("""
            QTableWidget { border: 1px solid #E0E0E0; border-radius: 4px; gridline-color: #F0F0F0; }
            QHeaderView::section { background-color: #F1F3F4; padding: 8px; border: none; font-weight: bold; color: #555; }
            QTableWidget::item { padding: 5px; color: #333; }
        """)
        content_layout.addWidget(self.table)

        self.lbl_empty = QLabel("Бүгін сатылым болған жоқ")
        self.lbl_empty.setAlignment(Qt.AlignCenter)
        self.lbl_empty.setStyleSheet("font-size: 18px; color: #AAA; margin-top: 50px;")
        self.lbl_empty.hide()
        content_layout.addWidget(self.lbl_empty)

        main_layout.addWidget(content_widget)

        footer = QFrame()
        footer.setFixedHeight(60)
        footer.setStyleSheet("border-top: 1px solid #E0E0E0;")
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(20, 0, 20, 0)
        footer_layout.addStretch()

        btn_print = QPushButton("🖨 Басып шығару")
        btn_print.setFixedSize(150, 35)
        btn_print.setCursor(Qt.PointingHandCursor)
        btn_print.clicked.connect(self.print_report) 
        
        btn_print.setStyleSheet("""
            QPushButton { background-color: #4462FF; color: white; border-radius: 4px; font-weight: bold; border: none; }
            QPushButton:hover { background-color: #3350DD; }
        """)
        
        btn_close = QPushButton("Жабу")
        btn_close.setFixedSize(100, 35)
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.clicked.connect(self.close)
        btn_close.setStyleSheet("""
            QPushButton { background-color: white; color: #333; border: 1px solid #CCC; border-radius: 4px; font-weight: bold; }
            QPushButton:hover { background-color: #F5F5F5; }
        """)

        footer_layout.addWidget(btn_print)
        footer_layout.addWidget(btn_close)

        main_layout.addWidget(footer)

        self.sales_data = [] 
        self.load_data()

    def load_data(self):
        date_str = self.report_date.toString("yyyy-MM-dd")
        self.sales_data = self.db.get_daily_sales_report(date_str)

        total_day_sum = 0
        if self.sales_data:
            total_day_sum = sum(float(row[6]) for row in self.sales_data)

        self.lbl_count.setText(f"Сатылым саны: {len(self.sales_data)} | Барлығы: {total_day_sum:,.2f}")

        if not self.sales_data:
            self.table.hide()
            self.lbl_empty.show()
            return
        
        self.lbl_empty.hide()
        self.table.show()
        self.table.setRowCount(0)

        for row_idx, row_data in enumerate(self.sales_data):
            self.table.insertRow(row_idx)
            
            sale_time = str(row_data[0])
            name = str(row_data[1])
            article = str(row_data[2]) if row_data[2] else ""
            qty = str(row_data[3])
            price = float(row_data[4])
            discount = str(row_data[5])
            total_row = float(row_data[6])

            self.table.setItem(row_idx, 0, QTableWidgetItem(str(row_idx + 1)))
            self.table.setItem(row_idx, 1, QTableWidgetItem(sale_time))
            self.table.setItem(row_idx, 2, QTableWidgetItem(name))
            self.table.setItem(row_idx, 3, QTableWidgetItem(article))
            self.table.setItem(row_idx, 4, QTableWidgetItem(qty))
            self.table.setItem(row_idx, 5, QTableWidgetItem(f"{price:.2f}"))
            self.table.setItem(row_idx, 6, QTableWidgetItem(discount))
            self.table.setItem(row_idx, 7, QTableWidgetItem(f"{total_row:.2f}"))

    def print_report(self):
        if not self.sales_data:
            QMessageBox.information(self, "Басып шығару", "Басып шығару үшін деректер жоқ")
            return

        html = """
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; font-size: 12pt; }
                h2 { text-align: center; margin-bottom: 20px; font-size: 18pt; }
                p { font-size: 12pt; margin-bottom: 10px; }
                table { width: 100%; border-collapse: collapse; margin-top: 10px; }
                th { 
                    border: 1px solid black; 
                    padding: 10px; 
                    background-color: #f2f2f2; 
                    font-weight: bold; 
                    font-size: 12pt;
                    text-align: left;
                }
                td { 
                    border: 1px solid black; 
                    padding: 8px; 
                    font-size: 11pt; 
                }
                .right { text-align: right; }
                .bold { font-weight: bold; }
            </style>
        </head>
        <body>
            <h2>ТАУАР ЕСЕБІ</h2>
            <p><b>Есеп күні:</b> """ + self.lbl_date_str + """</p>
            <table>
                <thead>
                    <tr>
                        <th>Уақыт</th>
                        <th>Атауы</th>
                        <th>Артикул</th>
                        <th>Саны</th>
                        <th>Бағасы</th>
                        <th>Сомасы</th>
                    </tr>
                </thead>
                <tbody>
        """
        
        total_sum = 0
        
        for row in self.sales_data:
            sale_time = str(row[0])
            name = str(row[1])
            article = str(row[2]) if row[2] else ""
            qty = str(row[3])
            price = float(row[4])
            row_sum = float(row[6])
            
            total_sum += row_sum

            html += f"""
                <tr>
                    <td>{sale_time}</td>
                    <td>{name}</td>
                    <td>{article}</td>
                    <td class="right">{qty}</td>
                    <td class="right">{price:.2f}</td>
                    <td class="right">{row_sum:.2f}</td>
                </tr>
            """

        html += f"""
                </tbody>
                <tfoot>
                    <tr>
                        <td colspan="5" class="right bold" style="padding: 15px;">ЖАЛПЫ СОМАСЫ:</td>
                        <td class="right bold" style="padding: 15px;">{total_sum:,.2f} KZT</td>
                    </tr>
                </tfoot>
            </table>
            <br><br>
            <p>Кассир: ________________________</p>
            <p>Администратор: ________________________</p>
        </body>
        </html>
        """

        document = QTextDocument()
        document.setHtml(html)

        printer = QPrinter(QPrinter.ScreenResolution)
        printer.setPageSize(QPageSize(QPageSize.A4))
        
        dialog = QPrintDialog(printer, self)
        
        if dialog.exec() == QPrintDialog.Accepted:
            document.print_(printer)