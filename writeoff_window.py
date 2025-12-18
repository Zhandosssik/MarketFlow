from PySide6.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QLineEdit, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QPushButton, QMessageBox, QAbstractItemView, 
                               QFrame, QComboBox, QSplitter)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QFont, QColor

class WriteOffWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Қоймадан есептен шығару")
        self.resize(1100, 600)
        self.db = db
        self.selected_item_id = None
        self.current_stock = 0
        
        self.setStyleSheet("""
            QDialog { background-color: #F5F6FA; }
            
            QLabel { 
                color: black; 
                font-size: 14px; 
            }
            
            QLineEdit { 
                background-color: white; 
                color: black; 
                border: 1px solid #ccc; 
                border-radius: 4px; 
                padding: 6px;
                font-size: 14px;
            }

            QComboBox { 
                background-color: white; 
                color: black; 
                border: 1px solid #ccc; 
                border-radius: 4px; 
                padding: 6px;
                font-size: 14px;
            }
            
            QComboBox QAbstractItemView {
                background-color: white;
                color: black; 
                selection-background-color: #DDD; 
                selection-color: black;
                border: 1px solid #ccc;
            }
        """)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(10)

        search_layout = QHBoxLayout()
        search_icon = QLabel("🔍")
        search_icon.setStyleSheet("color: #777; font-size: 16px;")
        search_layout.addWidget(search_icon)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Атауы, артикулы бойынша іздеу...")
        self.search_input.textChanged.connect(self.filter_table)
        search_layout.addWidget(self.search_input)
        
        main_layout.addLayout(search_layout)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(1) 
        
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Атауы", "Артикул", "Қалдық", "Қойма"])
        
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        
        self.table.setStyleSheet("""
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
                padding: 5px; 
                color: black; 
                border-bottom: 1px solid #f0f0f0;
            }
            QTableWidget::item:selected { 
                background-color: #FFE0E0; 
                color: black; 
            }
        """)
        self.table.itemClicked.connect(self.on_row_clicked)
        
        splitter.addWidget(self.table)

        right_panel = QFrame()
        right_panel.setStyleSheet("""
            QFrame { background-color: white; border: 1px solid #ccc; border-radius: 4px; }
            QLabel { border: none; }
        """)
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(20, 20, 20, 20)
        right_layout.setSpacing(15)

        panel_title = QLabel("Таңдалған тауар")
        panel_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #B71C1C; border: none;")
        right_layout.addWidget(panel_title)
        
        self.info_box = QFrame()
        self.info_box.setStyleSheet("""
            QFrame { background-color: #FFF5F5; border: 1px solid #FFCDD2; border-radius: 4px; }
            QLabel { border: none; color: black; font-size: 13px; }
        """)
        info_layout = QVBoxLayout(self.info_box)
        
        self.lbl_name = QLabel("Атауы: -")
        self.lbl_art = QLabel("Артикул: -")
        self.lbl_wh = QLabel("Қойма: -")
        self.lbl_stock = QLabel("Қалдық: -")
        self.lbl_price = QLabel("Сатып алу бағасы: -")
        
        info_layout.addWidget(self.lbl_name)
        info_layout.addWidget(self.lbl_art)
        info_layout.addWidget(self.lbl_wh)
        info_layout.addWidget(self.lbl_stock)
        info_layout.addWidget(self.lbl_price)
        
        right_layout.addWidget(self.info_box)

        right_layout.addWidget(QLabel("Есептен шығару саны", parent=right_panel))
        self.qty_input = QLineEdit()
        self.qty_input.setPlaceholderText("Санын енгізіңіз")
        right_layout.addWidget(self.qty_input)

        right_layout.addWidget(QLabel("Есептен шығару себебі", parent=right_panel))
        self.reason_combo = QComboBox()
        self.reason_combo.addItems(["Себебін таңдаңыз", "Бүліну", "Жарамдылық мерзімі өтті", "Жоғалу", "Тасымалдау кезіндегі сыну", "Басқа"])
        right_layout.addWidget(self.reason_combo)

        right_layout.addStretch()

        self.btn_writeoff = QPushButton(" Тауарды есептен шығару")
        self.btn_writeoff.setCursor(Qt.PointingHandCursor)
        self.btn_writeoff.setFixedHeight(45)
        self.btn_writeoff.clicked.connect(self.perform_writeoff)
        self.btn_writeoff.setStyleSheet("""
            QPushButton { 
                background-color: #D32F2F; 
                color: white; 
                font-weight: bold; 
                border-radius: 4px; 
                border: none; 
                font-size: 14px;
            }
            QPushButton:hover { background-color: #B71C1C; }
        """)
        right_layout.addWidget(self.btn_writeoff)

        splitter.addWidget(right_panel)
        
        splitter.setStretchFactor(0, 65)
        splitter.setStretchFactor(1, 35)
        
        main_layout.addWidget(splitter)

        footer = QHBoxLayout()
        self.status_lbl = QLabel("Барлық тауарлар: 0")
        footer.addWidget(self.status_lbl)
        
        footer.addStretch()
        
        btn_close = QPushButton("Жабу")
        btn_close.setFixedSize(120, 35)
        btn_close.clicked.connect(self.close)
        btn_close.setStyleSheet("""
            QPushButton { 
                background-color: #607D8B; 
                color: white; 
                border-radius: 4px; 
                font-weight: bold; 
            }
            QPushButton:hover { background-color: #546E7A; }
        """)
        footer.addWidget(btn_close)
        
        main_layout.addLayout(footer)

        self.load_data()

    def load_data(self):
        self.table.setRowCount(0)
        self.items_data = self.db.get_items_with_stock()
        
        self.populate_table(self.items_data)

    def populate_table(self, data):
        self.table.setRowCount(len(data))
        for row, item in enumerate(data):
            
            name_item = QTableWidgetItem(str(item[1]))
            name_item.setData(Qt.UserRole, item) 
            self.table.setItem(row, 0, name_item)
            
            self.table.setItem(row, 1, QTableWidgetItem(str(item[2] if item[2] else "")))
            
            stock_item = QTableWidgetItem(str(item[3]))
            stock_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 2, stock_item)
            
            self.table.setItem(row, 3, QTableWidgetItem(str(item[4])))
            
        self.status_lbl.setText(f"Барлық тауарлар: {len(data)}")

    def on_row_clicked(self, item):
        row = self.table.currentRow()
        data_item = self.table.item(row, 0)
        item_data = data_item.data(Qt.UserRole)
        
        self.selected_item_id = item_data[0]
        self.current_stock = item_data[3]
        
        self.lbl_name.setText(f"Атауы: <b>{item_data[1]}</b>")
        self.lbl_art.setText(f"Артикул: {item_data[2]}")
        self.lbl_wh.setText(f"Қойма: {item_data[4]}")
        self.lbl_stock.setText(f"Қалдық: <b>{item_data[3]}</b>")
        self.lbl_price.setText(f"Сатып алу бағасы: {item_data[5]} тг")
        
        self.qty_input.clear()
        self.qty_input.setFocus()

    def perform_writeoff(self):
        if not self.selected_item_id:
            QMessageBox.warning(self, "Қате", "Кестеден тауарды таңдаңыз!")
            return
            
        qty_text = self.qty_input.text()
        if not qty_text.isdigit():
            QMessageBox.warning(self, "Қате", "Дұрыс сан енгізіңіз!")
            return
            
        qty = int(qty_text)
        
        if qty <= 0:
            QMessageBox.warning(self, "Қате", "Саны 0-ден көп болуы керек!")
            return
            
        if qty > self.current_stock:
            QMessageBox.warning(self, "Қате", f"Қоймадағыдан көп есептен шығару мүмкін емес!\nҚолжетімді: {self.current_stock}")
            return
            
        reason = self.reason_combo.currentText()
        if reason == "Себебін таңдаңыз":
            QMessageBox.warning(self, "Қате", "Есептен шығару себебін көрсетіңіз!")
            return
            
        msg = QMessageBox(self)
        msg.setWindowTitle("Растау")
        msg.setText(f"{qty} дана тауарды '{reason}' себебімен есептен шығару керек пе?")
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg.setStyleSheet("QLabel{color: black;} QPushButton{color: black; background-color: white; border: 1px solid gray; padding: 5px;}")
        
        if msg.exec() == QMessageBox.Yes:
            success = self.db.process_writeoff(self.selected_item_id, qty, reason)
            
            if success:
                QMessageBox.information(self, "Сәтті", "Тауар есептен сәтті шығарылды!")
                self.lbl_name.setText("Атауы: -")
                self.lbl_stock.setText("Қалдық: -")
                self.lbl_art.setText("Артикул: -")
                self.lbl_wh.setText("Қойма: -")
                self.lbl_price.setText("Сатып алу бағасы: -")
                
                self.qty_input.clear()
                self.selected_item_id = None
                self.reason_combo.setCurrentIndex(0)
                
                self.load_data()
            else:
                QMessageBox.critical(self, "Қате", "Дерекқорға жазу кезінде қате орын алды.")

    def filter_table(self, text):
        text = text.lower()
        if hasattr(self, 'items_data'):
            filtered = []
            for item in self.items_data:
                if text in str(item[1]).lower() or text in str(item[2]).lower():
                    filtered.append(item)
            self.populate_table(filtered)