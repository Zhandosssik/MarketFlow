import openpyxl 
from openpyxl.styles import Font, Alignment, Border, Side

from PySide6.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QLineEdit, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QPushButton, QMessageBox, QAbstractItemView, 
                               QTextEdit, QFileDialog) 
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QFont, QColor

class ManufacturerEditDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("Өндіруші")
        self.setFixedSize(400, 350)
        
        self.setStyleSheet("""
            QDialog { background-color: white; }
            QLabel { 
                color: black; 
                font-size: 14px; 
                font-weight: bold; 
            }
            QLineEdit, QTextEdit { 
                color: black; 
                background-color: white;
                border: 1px solid #ccc; 
                border-radius: 4px; 
                padding: 5px;
                font-size: 14px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        layout.addWidget(QLabel("Атауы:"))
        self.name_edit = QLineEdit()
        layout.addWidget(self.name_edit)
        
        layout.addWidget(QLabel("Ел:"))
        self.country_edit = QLineEdit()
        layout.addWidget(self.country_edit)
        
        layout.addWidget(QLabel("Сипаттама:"))
        self.desc_edit = QTextEdit()
        layout.addWidget(self.desc_edit)
        
        layout.addStretch()

        btn_layout = QHBoxLayout()
        
        btn_save = QPushButton("Сақтау")
        btn_save.clicked.connect(self.accept)
        btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.setStyleSheet("""
            QPushButton { background-color: #4CAF50; color: white; border-radius: 4px; padding: 8px; font-weight: bold; }
            QPushButton:hover { background-color: #45a049; }
        """)
        
        btn_cancel = QPushButton("Болдырмау")
        btn_cancel.clicked.connect(self.reject)
        btn_cancel.setCursor(Qt.PointingHandCursor)
        btn_cancel.setStyleSheet("""
            QPushButton { background-color: #F44336; color: white; border-radius: 4px; padding: 8px; font-weight: bold; }
            QPushButton:hover { background-color: #D32F2F; }
        """)
        
        btn_layout.addWidget(btn_save)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)

        if data:
            self.name_edit.setText(str(data[1]))
            self.country_edit.setText(str(data[2]))
            self.desc_edit.setText(str(data[3]))

    def get_data(self):
        return self.name_edit.text(), self.country_edit.text(), self.desc_edit.toPlainText()


class ManufacturersWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Өндірушілер")
        self.resize(1000, 600)
        self.db = db
        
        self.setStyleSheet("""
            QDialog { background-color: #F5F6FA; }
            QLabel { color: black; }
            QLineEdit { color: black; background-color: white; }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        toolbar = QHBoxLayout()
        
        btn_add = self.create_btn(" Қосу", "#4CAF50", self.add_record)
        toolbar.addWidget(btn_add)

        btn_edit = self.create_btn(" Өзгерту", "#2196F3", self.edit_record)
        toolbar.addWidget(btn_edit)

        btn_del = self.create_btn(" Жою", "#F44336", self.delete_record)
        toolbar.addWidget(btn_del)
        
        btn_excel = self.create_btn(" Excel", "#107C10", self.export_to_excel) 
        toolbar.addWidget(btn_excel)

        toolbar.addSpacing(20)

        search_icon = QLabel("🔍")
        search_icon.setStyleSheet("color: #777; font-size: 16px; margin-right: 5px;")
        toolbar.addWidget(search_icon)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Іздеу...")
        self.search_input.setFixedHeight(35)
        self.search_input.setStyleSheet("""
            QLineEdit {
                background-color: white; 
                color: black; 
                border: 1px solid #ccc; 
                border-radius: 4px; 
                padding: 5px;
                font-size: 14px;
            }
        """)
        self.search_input.textChanged.connect(self.filter_table) 
        toolbar.addWidget(self.search_input)

        toolbar.addStretch()
        
        btn_update = QPushButton(" Тауарлардан жаңарту")
        btn_update.setFixedHeight(35)
        btn_update.setCursor(Qt.PointingHandCursor)
        btn_update.setStyleSheet("""
            QPushButton {
                background-color: white; 
                color: black; 
                border: 1px solid #ccc; 
                border-radius: 4px; 
                padding: 5px 15px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #E0E0E0; }
        """)
        toolbar.addWidget(btn_update)
        
        layout.addLayout(toolbar)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Өндіруші", "Ел", "Сипаттама"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        
        self.table.setStyleSheet("""
            QTableWidget { 
                background-color: white; 
                color: black;            
                gridline-color: #E0E0E0; 
                border: 1px solid #ccc; 
                font-size: 14px;
            }
            QHeaderView::section { 
                background-color: #F1F1F1; 
                color: black;            
                border: none; 
                border-bottom: 2px solid #ccc; 
                padding: 6px; 
                font-weight: bold;
            }
            QTableWidget::item { 
                padding: 5px; 
                color: black;            
                border-bottom: 1px solid #f0f0f0;
            }
            QTableWidget::item:selected {
                background-color: #E3F2FD; 
                color: black;
            }
        """)
        
        layout.addWidget(self.table)

        footer = QHBoxLayout()
        self.status_lbl = QLabel("Барлық өндірушілер: 0")
        self.status_lbl.setStyleSheet("color: black; font-size: 14px;")
        footer.addWidget(self.status_lbl)
        
        footer.addStretch()
        
        btn_close = QPushButton("Жабу")
        btn_close.setFixedSize(120, 35)
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.clicked.connect(self.close)
        btn_close.setStyleSheet("""
            QPushButton { background-color: #607D8B; color: white; border-radius: 4px; font-weight: bold; }
            QPushButton:hover { background-color: #546E7A; }
        """)
        footer.addWidget(btn_close)
        
        layout.addLayout(footer)

        self.load_data()

    def create_btn(self, text, color, func):
        btn = QPushButton(text)
        btn.clicked.connect(func)
        btn.setFixedSize(110, 35)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color}; 
                color: white; 
                font-weight: bold; 
                border-radius: 4px;
                border: none;
            }}
            QPushButton:hover {{ opacity: 0.9; }}
        """)
        return btn

    def load_data(self):
        self.table.setRowCount(0)
        self.manufacturers_data = self.db.get_all_manufacturers()
        self.populate_table(self.manufacturers_data)

    def populate_table(self, data):
        self.table.setRowCount(len(data))
        for row_idx, row_data in enumerate(data):
            name_item = QTableWidgetItem(str(row_data[1]))
            name_item.setData(Qt.UserRole, row_data[0]) 
            self.table.setItem(row_idx, 0, name_item)
            
            country_val = str(row_data[2]) if row_data[2] else ""
            self.table.setItem(row_idx, 1, QTableWidgetItem(country_val))
            
            desc_val = str(row_data[3]) if row_data[3] else ""
            self.table.setItem(row_idx, 2, QTableWidgetItem(desc_val))
            
        self.status_lbl.setText(f"Барлық өндірушілер: {len(data)}")

    def add_record(self):
        dialog = ManufacturerEditDialog(self)
        if dialog.exec() == 1:
            name, country, desc = dialog.get_data()
            if name:
                self.db.add_manufacturer(name, country, desc)
                self.load_data()

    def edit_record(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Назар аударыңыз", "Өзгерту үшін қатарды таңдаңыз")
            return
            
        m_id = self.table.item(row, 0).data(Qt.UserRole)
        name = self.table.item(row, 0).text()
        country = self.table.item(row, 1).text()
        desc = self.table.item(row, 2).text()
        
        data = (m_id, name, country, desc)
        
        dialog = ManufacturerEditDialog(self, data)
        if dialog.exec() == 1:
            new_name, new_country, new_desc = dialog.get_data()
            if new_name:
                self.db.update_manufacturer(m_id, new_name, new_country, new_desc)
                self.load_data()

    def delete_record(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Назар аударыңыз", "Жою үшін қатарды таңдаңыз")
            return
            
        m_id = self.table.item(row, 0).data(Qt.UserRole)
        name = self.table.item(row, 0).text()
        
        msg = QMessageBox(self)
        msg.setWindowTitle("Жою")
        msg.setText(f"'{name}' өндірушісін жою керек пе?")
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg.setStyleSheet("QLabel { color: black; } QPushButton { color: black; } background-color: white;")
        
        if msg.exec() == QMessageBox.Yes:
            self.db.delete_manufacturer(m_id)
            self.load_data()

    def export_to_excel(self):
        if not self.manufacturers_data:
            QMessageBox.warning(self, "Қате", "Экспорттауға деректер жоқ")
            return

        file_path, _ = QFileDialog.getSaveFileName(self, "Excel-ге сақтау", "Өндірушілер.xlsx", "Excel Files (*.xlsx)")
        
        if not file_path:
            return 

        try:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Өндірушілер"

            headers = ["Өндіруші", "Ел", "Сипаттама"]
            ws.append(headers)
            
            for col_num, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col_num)
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal="center")
                thin = Side(border_style="thin", color="000000")
                cell.border = Border(bottom=thin)

            for row_data in self.manufacturers_data:
                ws.append([row_data[1], row_data[2], row_data[3]])

            for col in ws.columns:
                max_length = 0
                column = col[0].column_letter 
                for cell in col:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = (max_length + 2)
                ws.column_dimensions[column].width = adjusted_width

            wb.save(file_path)
            QMessageBox.information(self, "Сәтті", f"Деректер сәтті сақталды:\n{file_path}")
            
        except Exception as e:
            QMessageBox.critical(self, "Қате", f"Файлды сақтау мүмкін болмады:\n{e}")

    def filter_table(self, text):
        filtered_data = []
        text = text.lower()
        if hasattr(self, 'manufacturers_data'):
            for row in self.manufacturers_data:
                if text in str(row[1]).lower():
                    filtered_data.append(row)
            self.populate_table(filtered_data)