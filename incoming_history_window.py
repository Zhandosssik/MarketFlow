from PySide6.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QLineEdit, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QPushButton, QMessageBox, QAbstractItemView)
from PySide6.QtCore import Qt, QSize, QDate
from PySide6.QtGui import QIcon, QFont, QColor, QTextDocument, QPageSize
from PySide6.QtPrintSupport import QPrinter, QPrintDialog

class IncomingHistoryWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Тауарлардың келу тарихы")
        self.resize(1200, 700)
        self.db = db
        
        self.setStyleSheet("""
            QDialog { background-color: #F5F6FA; }
            QLabel { color: black; font-size: 14px; }
            QLineEdit { 
                background-color: white; color: black; border: 1px solid #ccc; 
                border-radius: 4px; padding: 6px; 
            }
            QTableWidget { 
                background-color: white; color: black; border: 1px solid #ccc; font-size: 13px;
            }
            QHeaderView::section { 
                background-color: #EFEFEF; color: black; font-weight: bold; border: none; padding: 8px;
            }
            QTableWidget::item { color: black; padding: 5px; border-bottom: 1px solid #eee; }
            QTableWidget::item:selected { background-color: #E3F2FD; color: black; }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        toolbar = QHBoxLayout()
        
        btn_print = QPushButton(" Басып шығару")
        btn_print.setFixedSize(150, 35)
        btn_print.setCursor(Qt.PointingHandCursor)
        btn_print.clicked.connect(self.print_invoice)
        btn_print.setStyleSheet("""
            QPushButton { background-color: #4CAF50; color: white; font-weight: bold; border-radius: 4px; border: none; }
            QPushButton:hover { background-color: #45a049; }
        """)
        toolbar.addWidget(btn_print)

        toolbar.addStretch()

        toolbar.addWidget(QLabel("🔍"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Тауар, штрих-код, жеткізуші бойынша іздеу...")
        self.search_input.setFixedWidth(350)
        self.search_input.textChanged.connect(self.filter_table)
        toolbar.addWidget(self.search_input)

        btn_refresh = QPushButton(" Жаңарту")
        btn_refresh.setFixedSize(110, 35)
        btn_refresh.setCursor(Qt.PointingHandCursor)
        btn_refresh.clicked.connect(self.load_data)
        btn_refresh.setStyleSheet("""
            QPushButton { background-color: white; color: #1976D2; border: 1px solid #1976D2; border-radius: 4px; font-weight: bold; }
            QPushButton:hover { background-color: #E3F2FD; }
        """)
        toolbar.addWidget(btn_refresh)
        
        layout.addLayout(toolbar)

        self.table = QTableWidget()
        columns = [
            "Күні", "Уақыты", "Атауы", "Штрих-код", 
            "Жеткізуші", "Жүкқұжат", "Саны", 
            "Сатып алу бағасы", "Сату бағасы", "Рәсімдеген"
        ]
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(2, QHeaderView.Stretch) 
        self.table.setColumnWidth(0, 100) 
        self.table.setColumnWidth(6, 80)  
        
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        
        layout.addWidget(self.table)

        footer = QHBoxLayout()
        self.status_lbl = QLabel("Барлық жазбалар: 0")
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
        self.history_data = self.db.get_incoming_history() 
        self.populate_table(self.history_data)

    def populate_table(self, data):
        self.table.setRowCount(len(data))
        for row, item in enumerate(data):
            self.table.setItem(row, 0, QTableWidgetItem(str(item[0])))
            self.table.setItem(row, 1, QTableWidgetItem(str(item[1])))
            self.table.setItem(row, 2, QTableWidgetItem(str(item[2])))
            self.table.setItem(row, 3, QTableWidgetItem(str(item[3] if item[3] else "")))
            self.table.setItem(row, 4, QTableWidgetItem(str(item[4])))
            self.table.setItem(row, 5, QTableWidgetItem(str(item[5])))
            
            qty_item = QTableWidgetItem(str(item[6]))
            qty_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 6, qty_item)
            
            self.table.setItem(row, 7, QTableWidgetItem(f"{item[7]:.2f}"))
            self.table.setItem(row, 8, QTableWidgetItem(f"{item[8]:.2f}"))
            self.table.setItem(row, 9, QTableWidgetItem(str(item[9])))
            
        self.status_lbl.setText(f"Барлық жазбалар: {len(data)}")

    def filter_table(self, text):
        text = text.lower()
        if hasattr(self, 'history_data'):
            filtered = []
            for item in self.history_data:
                if (text in str(item[2]).lower() or 
                    text in str(item[3]).lower() or 
                    text in str(item[4]).lower()):
                    filtered.append(item)
            self.populate_table(filtered)

    def print_invoice(self):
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
            <h2>КІРІС ЖҮКҚҰЖАТЫ</h2>
            <p><b>Құрылған күні:</b> """ + QDate.currentDate().toString("dd.MM.yyyy") + """</p>
            <table>
                <thead>
                    <tr>
                        <th>Күні</th>
                        <th>Атауы</th>
                        <th>Жеткізуші</th>
                        <th>Жүкқұжат №</th>
                        <th>Саны</th>
                        <th>Сатып алу бағасы</th>
                        <th>Сомасы</th>
                    </tr>
                </thead>
                <tbody>
        """
        
        total_sum = 0
        
        for row in range(self.table.rowCount()):
            if self.table.isRowHidden(row):
                continue

            date = self.table.item(row, 0).text()
            name = self.table.item(row, 2).text()
            supplier = self.table.item(row, 4).text()
            doc_id = self.table.item(row, 5).text()
            qty = self.table.item(row, 6).text()
            price_in = self.table.item(row, 7).text()
            
            try:
                row_sum = float(qty) * float(price_in)
                total_sum += row_sum
            except:
                row_sum = 0

            html += f"""
                <tr>
                    <td>{date}</td>
                    <td>{name}</td>
                    <td>{supplier}</td>
                    <td>{doc_id}</td>
                    <td class="right">{qty}</td>
                    <td class="right">{price_in}</td>
                    <td class="right">{row_sum:.2f}</td>
                </tr>
            """

        html += f"""
                </tbody>
                <tfoot>
                    <tr>
                        <td colspan="6" class="right bold" style="padding: 15px;">ЖАЛПЫ СОМАСЫ:</td>
                        <td class="right bold" style="padding: 15px;">{total_sum:.2f} KZT</td>
                    </tr>
                </tfoot>
            </table>
            <br><br>
            <p>Қабылдағанның қолы: ________________________</p>
            <p>Тапсырғанның қолы: ________________________</p>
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