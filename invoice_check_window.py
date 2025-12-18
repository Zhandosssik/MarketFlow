from PySide6.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QLineEdit, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QPushButton, QMessageBox, QAbstractItemView)
from PySide6.QtCore import Qt, QSize, QDate
from PySide6.QtGui import QIcon, QFont, QColor, QTextDocument, QPageSize
from PySide6.QtPrintSupport import QPrinter, QPrintDialog

class InvoiceItemsDialog(QDialog):
    def __init__(self, db, doc_id, supplier, date, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Жүкқұжат №{doc_id} - Жеткізуші: {supplier}")
        self.resize(800, 500)
        self.db = db
        self.doc_id = doc_id
        
        self.setStyleSheet("""
            QDialog { background-color: white; }
            QLabel { color: black; font-size: 14px; font-weight: bold; }
            QTableWidget { color: black; border: 1px solid #ccc; font-size: 13px; }
            QHeaderView::section { background-color: #EFEFEF; color: black; padding: 5px; border: none; }
        """)
        
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel(f"Жеткізуші: {supplier}"))
        layout.addWidget(QLabel(f"Күні: {date}"))
        
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Атауы", "Штрих-код", "Саны", "Бағасы", "Сомасы"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        layout.addWidget(self.table)
        
        btn_close = QPushButton("Жабу")
        btn_close.clicked.connect(self.accept)
        btn_close.setFixedSize(100, 35)
        btn_close.setStyleSheet("background-color: #607D8B; color: white; border-radius: 4px;")
        layout.addWidget(btn_close, alignment=Qt.AlignRight)
        
        self.load_items()

    def load_items(self):
        items = self.db.get_invoice_items(self.doc_id)
        self.table.setRowCount(len(items))
        for row, item in enumerate(items):
            self.table.setItem(row, 0, QTableWidgetItem(str(item[0])))
            self.table.setItem(row, 1, QTableWidgetItem(str(item[1])))
            self.table.setItem(row, 2, QTableWidgetItem(str(item[2])))
            self.table.setItem(row, 3, QTableWidgetItem(f"{item[3]:.2f}"))
            self.table.setItem(row, 4, QTableWidgetItem(f"{item[4]:.2f}"))


class InvoiceCheckWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Кіріс жүкқұжаттарын тексеру")
        self.resize(1100, 600)
        self.db = db
        
        self.setStyleSheet("""
            QDialog { background-color: #F5F6FA; }
            QLabel { color: black; font-size: 14px; }
            QLineEdit { 
                background-color: white; 
                color: black; 
                border: 1px solid #ccc; 
                border-radius: 4px; 
                padding: 6px;
                font-size: 14px;
            }
            QTableWidget { 
                background-color: white; 
                color: black; 
                border: 1px solid #ccc; 
                font-size: 14px;
            }
            QHeaderView::section { 
                background-color: #EFEFEF; 
                color: black; 
                font-weight: bold; 
                border: none; 
                padding: 8px; 
                border-bottom: 2px solid #ccc;
            }
            QTableWidget::item { 
                color: black; 
                padding: 5px; 
                border-bottom: 1px solid #eee; 
            }
            QTableWidget::item:selected {
                background-color: #E3F2FD;
                color: black;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        toolbar = QHBoxLayout()
        
        btn_view = QPushButton(" Қарау")
        btn_view.setFixedSize(120, 35)
        btn_view.setCursor(Qt.PointingHandCursor)
        btn_view.clicked.connect(self.view_invoice)
        btn_view.setStyleSheet("""
            QPushButton { background-color: white; color: #1976D2; border: 1px solid #1976D2; border-radius: 4px; font-weight: bold; }
            QPushButton:hover { background-color: #E3F2FD; }
        """)
        toolbar.addWidget(btn_view)

        btn_print = QPushButton(" Басып шығару")
        btn_print.setFixedSize(150, 35)
        btn_print.setCursor(Qt.PointingHandCursor)
        btn_print.clicked.connect(self.print_invoice)
        btn_print.setStyleSheet("""
            QPushButton { background-color: white; color: #2E7D32; border: 1px solid #2E7D32; border-radius: 4px; font-weight: bold; }
            QPushButton:hover { background-color: #E8F5E9; }
        """)
        toolbar.addWidget(btn_print)

        btn_del = QPushButton(" Жою")
        btn_del.setFixedSize(100, 35)
        btn_del.setCursor(Qt.PointingHandCursor)
        btn_del.clicked.connect(self.delete_invoice)
        btn_del.setStyleSheet("""
            QPushButton { background-color: white; color: #D32F2F; border: 1px solid #D32F2F; border-radius: 4px; font-weight: bold; }
            QPushButton:hover { background-color: #FFEBEE; }
        """)
        toolbar.addWidget(btn_del)

        toolbar.addStretch()

        toolbar.addWidget(QLabel("🔍"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Нөмір, жеткізуші бойынша іздеу...")
        self.search_input.setFixedWidth(300)
        self.search_input.textChanged.connect(self.filter_table)
        toolbar.addWidget(self.search_input)

        btn_refresh = QPushButton(" Жаңарту")
        btn_refresh.setFixedSize(100, 35)
        btn_refresh.clicked.connect(self.load_data)
        btn_refresh.setStyleSheet("""
            QPushButton { background-color: white; color: #1976D2; border: 1px solid #1976D2; border-radius: 4px; font-weight: bold; }
            QPushButton:hover { background-color: #E3F2FD; }
        """)
        toolbar.addWidget(btn_refresh)
        
        layout.addLayout(toolbar)

        self.table = QTableWidget()
        columns = ["Жүкқұжат №", "Жеткізуші", "Күні", "Сомасы (тг)", "Позициялар", "Рәсімдеген"]
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch) 
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.cellDoubleClicked.connect(self.view_invoice) 
        
        layout.addWidget(self.table)

        footer = QHBoxLayout()
        self.status_lbl = QLabel("Барлық жүкқұжаттар: 0")
        footer.addWidget(self.status_lbl)
        
        footer.addStretch()
        
        btn_close = QPushButton("Жабу")
        btn_close.setFixedSize(120, 35)
        btn_close.clicked.connect(self.close)
        btn_close.setStyleSheet("""
            QPushButton { background-color: #607D8B; color: white; border-radius: 4px; font-weight: bold; border: none; }
            QPushButton:hover { background-color: #546E7A; }
        """)
        footer.addWidget(btn_close)
        
        layout.addLayout(footer)

        self.load_data()

    def load_data(self):
        self.table.setRowCount(0)
        self.invoices_data = self.db.get_all_invoices()
        self.populate_table(self.invoices_data)

    def populate_table(self, data):
        self.table.setRowCount(len(data))
        for row, item in enumerate(data):
            
            id_item = QTableWidgetItem(str(item[0]))
            id_item.setData(Qt.UserRole, item) 
            self.table.setItem(row, 0, id_item)
            
            self.table.setItem(row, 1, QTableWidgetItem(str(item[1])))
            self.table.setItem(row, 2, QTableWidgetItem(str(item[2])))
            self.table.setItem(row, 3, QTableWidgetItem(f"{item[3]:.2f}"))
            self.table.setItem(row, 4, QTableWidgetItem(str(item[4])))
            self.table.setItem(row, 5, QTableWidgetItem(str(item[5])))
            
        self.status_lbl.setText(f"Барлық жүкқұжаттар: {len(data)}")

    def view_invoice(self):
        row = self.table.currentRow()
        if row < 0:
            return
            
        data = self.table.item(row, 0).data(Qt.UserRole)
        
        dialog = InvoiceItemsDialog(self.db, data[0], data[1], data[2], self)
        dialog.exec()

    def delete_invoice(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Назар аударыңыз", "Жою үшін жүкқұжатты таңдаңыз")
            return
            
        doc_id = self.table.item(row, 0).text()
        
        msg = QMessageBox(self)
        msg.setWindowTitle("Жою")
        msg.setText(f"№{doc_id} жүкқұжатын және оның барлық тауарларын жою керек пе?")
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg.setStyleSheet("QLabel{color: black;} QPushButton{color: black; background: white; border: 1px solid gray;}")
        
        if msg.exec() == QMessageBox.Yes:
            self.db.delete_invoice(doc_id)
            self.load_data()

    def filter_table(self, text):
        text = text.lower()
        if hasattr(self, 'invoices_data'):
            filtered = []
            for item in self.invoices_data:
                if text in str(item[0]).lower() or text in str(item[1]).lower():
                    filtered.append(item)
            self.populate_table(filtered)

    def print_invoice(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Назар аударыңыз", "Басып шығару үшін жүкқұжатты таңдаңыз")
            return

        data = self.table.item(row, 0).data(Qt.UserRole)
        doc_id = data[0]
        supplier = data[1]
        date = data[2]
        
        items = self.db.get_invoice_items(doc_id)
        
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; font-size: 12pt; }}
                h2 {{ text-align: center; margin-bottom: 20px; font-size: 18pt; }}
                p {{ font-size: 12pt; margin-bottom: 5px; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
                th {{ border: 1px solid black; padding: 10px; background-color: #f2f2f2; font-size: 12pt; text-align: left; }}
                td {{ border: 1px solid black; padding: 8px; font-size: 11pt; }}
                .right {{ text-align: right; }}
                .bold {{ font-weight: bold; }}
            </style>
        </head>
        <body>
            <h2>КІРІС ЖҮКҚҰЖАТЫ №{doc_id}</h2>
            <p><b>Жеткізуші:</b> {supplier}</p>
            <p><b>Күні:</b> {date}</p>
            <table>
                <thead>
                    <tr>
                        <th>Атауы</th>
                        <th>Штрих-код</th>
                        <th>Саны</th>
                        <th>Бағасы</th>
                        <th>Сомасы</th>
                    </tr>
                </thead>
                <tbody>
        """
        
        total_sum = 0
        for item in items:
            total_sum += item[4]
            html += f"""
                <tr>
                    <td>{item[0]}</td>
                    <td>{item[1]}</td>
                    <td class="right">{item[2]}</td>
                    <td class="right">{item[3]:.2f}</td>
                    <td class="right">{item[4]:.2f}</td>
                </tr>
            """

        html += f"""
                </tbody>
                <tfoot>
                    <tr>
                        <td colspan="4" class="right bold" style="padding: 15px;">ЖАЛПЫ СОМАСЫ:</td>
                        <td class="right bold" style="padding: 15px;">{total_sum:.2f}</td>
                    </tr>
                </tfoot>
            </table>
            <br><br>
            <p>Қабылдаған: ________________________</p>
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