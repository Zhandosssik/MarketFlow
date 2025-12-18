from PySide6.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QLineEdit, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QPushButton, QMessageBox, QAbstractItemView)
from PySide6.QtCore import Qt, QSize, QDate
from PySide6.QtGui import QIcon, QFont, QColor, QTextDocument, QPageSize
from PySide6.QtPrintSupport import QPrinter, QPrintDialog

class SupplierReturnsHistoryWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Жеткізушілерге қайтару тарихы")
        self.resize(1200, 600)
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
                font-size: 13px;
                gridline-color: #E0E0E0;
            }
            QHeaderView::section { 
                background-color: #F5F5F5; 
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
                background-color: #D1E8FF; 
                color: black; 
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        toolbar = QHBoxLayout()
        
        btn_print = QPushButton(" Басып шығару")
        btn_print.setFixedSize(150, 35)
        btn_print.setCursor(Qt.PointingHandCursor)
        btn_print.clicked.connect(self.print_report)
        btn_print.setStyleSheet("""
            QPushButton { 
                background-color: #E65100; 
                color: white; 
                font-weight: bold; 
                border-radius: 4px; 
                border: none; 
            }
            QPushButton:hover { background-color: #EF6C00; }
        """)
        toolbar.addWidget(btn_print)

        toolbar.addStretch()

        toolbar.addWidget(QLabel("🔍"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Тауар, жеткізуші, себебі бойынша іздеу...")
        self.search_input.setFixedWidth(350)
        self.search_input.textChanged.connect(self.filter_table)
        toolbar.addWidget(self.search_input)

        btn_refresh = QPushButton(" Жаңарту")
        btn_refresh.setFixedSize(110, 35)
        btn_refresh.setCursor(Qt.PointingHandCursor)
        btn_refresh.clicked.connect(self.load_data)
        btn_refresh.setStyleSheet("""
            QPushButton { 
                background-color: white; 
                color: #1976D2; 
                border: 1px solid #1976D2; 
                border-radius: 4px; 
                font-weight: bold; 
            }
            QPushButton:hover { background-color: #E3F2FD; }
        """)
        toolbar.addWidget(btn_refresh)
        
        layout.addLayout(toolbar)

        self.table = QTableWidget()
        columns = [
            "Күні", "Уақыты", "Жеткізуші", "Атауы", 
            "Штрих-код", "Саны", "Бағасы", "Себебі", "Рәсімдеген"
        ]
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch) 
        self.table.setColumnWidth(0, 100) 
        self.table.setColumnWidth(5, 70)  
        
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        
        layout.addWidget(self.table)

        footer = QHBoxLayout()
        self.status_lbl = QLabel("Барлық жазбалар: 0 | Көрсетілгені: 0")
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
        self.history_data = self.db.get_supplier_returns_history()
        self.populate_table(self.history_data)

    def populate_table(self, data):
        self.table.setRowCount(len(data))
        for row, item in enumerate(data):
            self.table.setItem(row, 0, QTableWidgetItem(str(item[0])))
            self.table.setItem(row, 1, QTableWidgetItem(str(item[1])))
            self.table.setItem(row, 2, QTableWidgetItem(str(item[2])))
            self.table.setItem(row, 3, QTableWidgetItem(str(item[3])))
            self.table.setItem(row, 4, QTableWidgetItem(str(item[4] if item[4] else "")))
            
            qty_item = QTableWidgetItem(str(item[5]))
            qty_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 5, qty_item)
            
            self.table.setItem(row, 6, QTableWidgetItem(f"{item[6]:.2f} тг"))
            
            reason_item = QTableWidgetItem(str(item[7]))
            reason_item.setForeground(QColor("#E65100")) 
            self.table.setItem(row, 7, reason_item)
            
            self.table.setItem(row, 8, QTableWidgetItem(str(item[8])))
            
        self.status_lbl.setText(f"Барлық жазбалар: {len(self.history_data)} | Көрсетілгені: {len(data)}")

    def filter_table(self, text):
        text = text.lower()
        if hasattr(self, 'history_data'):
            filtered = []
            for item in self.history_data:
                if (text in str(item[3]).lower() or 
                    text in str(item[2]).lower() or 
                    text in str(item[7]).lower()):
                    filtered.append(item)
            self.populate_table(filtered)

    def print_report(self):
        html = """
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; font-size: 12pt; }
                h2 { text-align: center; font-size: 16pt; margin-bottom: 20px; }
                table { width: 100%; border-collapse: collapse; }
                th { border: 1px solid black; padding: 8px; background-color: #eee; font-weight: bold; }
                td { border: 1px solid black; padding: 6px; }
                .center { text-align: center; }
            </style>
        </head>
        <body>
            <h2>Жеткізушілерге қайтару тарихы</h2>
            <p>Құрылған күні: """ + QDate.currentDate().toString("dd.MM.yyyy") + """</p>
            <table>
                <thead>
                    <tr>
                        <th>Күні</th>
                        <th>Жеткізуші</th>
                        <th>Тауар</th>
                        <th>Саны</th>
                        <th>Себебі</th>
                    </tr>
                </thead>
                <tbody>
        """
        
        for row in range(self.table.rowCount()):
            if self.table.isRowHidden(row): continue
            
            date = self.table.item(row, 0).text()
            supp = self.table.item(row, 2).text()
            name = self.table.item(row, 3).text()
            qty = self.table.item(row, 5).text()
            reason = self.table.item(row, 7).text()
            
            html += f"""
                <tr>
                    <td>{date}</td>
                    <td>{supp}</td>
                    <td>{name}</td>
                    <td class="center">{qty}</td>
                    <td>{reason}</td>
                </tr>
            """
            
        html += """
                </tbody>
            </table>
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