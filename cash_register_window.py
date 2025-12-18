from edit_product_window import ProductEditDialog
from warehouse_state_window import WarehouseStateWindow
from product_report_window import ProductReportWindow
from return_window import ReturnWindow
from PySide6.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QLineEdit, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QPushButton, QMessageBox, QFrame, 
                               QDateEdit, QAbstractItemView, QDoubleSpinBox, 
                               QGridLayout, QSizePolicy, QAbstractSpinBox, QApplication)
from PySide6.QtCore import Qt, QSize, QDate
from PySide6.QtGui import QIcon, QFont, QColor
import sys
import qtawesome as qta 

class CashRegisterWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Касса - Сату")
        
        self.setWindowFlags(Qt.Window)
        self.showFullScreen() 
        
        self.db = db
        self.cart_items = []
        
        # === ГЛОБАЛЬНЫЕ СТИЛИ ===
        self.setStyleSheet("""
            QWidget { 
                background-color: #F0F2F5; 
                font-family: 'Segoe UI', Arial, sans-serif;
                color: black;
            }
            QLineEdit, QDateEdit, QDoubleSpinBox { 
                background-color: white; 
                color: black; 
                border: 1px solid #D1D5DB; 
                border-radius: 4px; 
                padding: 2px 5px;
                font-size: 13px;
            }
            QLineEdit:focus, QDateEdit:focus, QDoubleSpinBox:focus {
                border: 1px solid #2196F3;
            }
            QLabel {
                color: #374151;
                font-size: 13px;
            }
            QTableWidget { 
                background-color: white; 
                color: black; 
                border: none;
                gridline-color: #E5E7EB;
                font-size: 13px;
            }
            QHeaderView::section { 
                background-color: #F9FAFB; 
                color: #374151; 
                font-weight: bold; 
                border: none; 
                padding: 5px;
                border-bottom: 2px solid #E5E7EB;
            }
            QTableWidget::item { 
                padding: 2px; 
                border-bottom: 1px solid #F3F4F6;
            }
            QTableWidget::item:selected {
                background-color: #E3F2FD;
                color: black;
            }
        """)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Контейнер
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(10, 10, 10, 10) 
        content_layout.setSpacing(10)

        # ==========================================
        # 1. ЖОҒАРҒЫ ПАНЕЛЬ
        # ==========================================
        top_bar = QHBoxLayout()
        top_bar.setSpacing(8)
        
        search_lbl = QLabel("Іздеу:") 
        top_bar.addWidget(search_lbl)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Штрих-код...")
        self.search_input.setFixedHeight(30)
        self.search_input.returnPressed.connect(self.search_product)
        self.search_input.setFocus()
        top_bar.addWidget(self.search_input, stretch=2)

        top_bar.addWidget(QLabel("Күні"))
        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setFixedHeight(30)
        self.date_edit.setFixedWidth(100)
        top_bar.addWidget(self.date_edit)

        top_bar.addStretch(1)

        # --- БАТЫРМАЛАР ---
        
        # 1. Болдырмау
        btn_cancel_last = QPushButton("Болдырмау")
        btn_cancel_last.setFixedSize(90, 30)
        btn_cancel_last.setCursor(Qt.PointingHandCursor)
        btn_cancel_last.clicked.connect(self.delete_selected_product)
        btn_cancel_last.setStyleSheet("QPushButton { background-color: #DC2626; color: white; border-radius: 4px; font-weight: bold; font-size: 12px; } QPushButton:hover { background-color: #B91C1C; }")
        
        # 2. Барлығын болдырмау
        btn_cancel_all = QPushButton("Барлығын болдырмау")
        btn_cancel_all.setFixedSize(160, 30) 
        btn_cancel_all.setCursor(Qt.PointingHandCursor)
        btn_cancel_all.clicked.connect(self.clear_cart)
        btn_cancel_all.setStyleSheet("QPushButton { background-color: #4B5563; color: white; border-radius: 4px; font-weight: bold; font-size: 12px; } QPushButton:hover { background-color: #374151; }")
        
        # 3. Қайтару
        btn_return = QPushButton("Қайтару")
        btn_return.setFixedSize(80, 30)
        btn_return.setCursor(Qt.PointingHandCursor)
        btn_return.clicked.connect(self.open_return_window)
        btn_return.setStyleSheet("QPushButton { background-color: #2563EB; color: white; border-radius: 4px; font-weight: bold; font-size: 12px; } QPushButton:hover { background-color: #1D4ED8; }")

        # 4. Жабу
        btn_close = QPushButton("✕")
        btn_close.setFixedSize(40, 30)
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.clicked.connect(self.close)
        btn_close.setStyleSheet("QPushButton { background-color: #B71C1C; color: white; border-radius: 4px; font-weight: bold; } QPushButton:hover { background-color: #FF0000; }")

        top_bar.addWidget(btn_cancel_last)
        top_bar.addWidget(btn_cancel_all)
        top_bar.addWidget(btn_return)
        top_bar.addWidget(btn_close) 

        content_layout.addLayout(top_bar)

        # ==========================================
        # 2. ТӨЛЕМ ПАНЕЛІ (Compact)
        # ==========================================
        pay_frame = QFrame()
        pay_frame.setStyleSheet("background-color: white; border-radius: 8px; border: 1px solid #E5E7EB;")
        pay_layout = QHBoxLayout(pay_frame)
        pay_layout.setContentsMargins(15, 8, 15, 8)
        pay_layout.setSpacing(15)

        pay_layout.addWidget(QLabel("Соңғы чек"))
        pay_layout.addStretch()

        input_style = "font-size: 16px; font-weight: bold; border: 1px solid #D1D5DB;"
        read_style = "font-size: 16px; font-weight: bold; background: #F3F4F6; border: 1px solid #D1D5DB;"

        pay_layout.addWidget(QLabel("Төлеуге"))
        self.lbl_total = QLineEdit("0,00")
        self.lbl_total.setReadOnly(True)
        self.lbl_total.setAlignment(Qt.AlignRight)
        self.lbl_total.setFixedWidth(130)
        self.lbl_total.setStyleSheet(read_style)
        pay_layout.addWidget(self.lbl_total)

        pay_layout.addWidget(QLabel("Алынды"))
        self.inp_received = QDoubleSpinBox()
        self.inp_received.setButtonSymbols(QAbstractSpinBox.NoButtons)
        self.inp_received.setRange(0, 10000000)
        self.inp_received.setAlignment(Qt.AlignRight)
        self.inp_received.setFixedWidth(130)
        self.inp_received.setStyleSheet(input_style)
        self.inp_received.valueChanged.connect(self.calculate_change)
        pay_layout.addWidget(self.inp_received)

        pay_layout.addWidget(QLabel("Қайтарым"))
        self.lbl_change = QLineEdit("0,00")
        self.lbl_change.setReadOnly(True)
        self.lbl_change.setAlignment(Qt.AlignRight)
        self.lbl_change.setFixedWidth(130)
        self.lbl_change.setStyleSheet(read_style + "color: #059669;")
        pay_layout.addWidget(self.lbl_change)

        content_layout.addWidget(pay_frame)

        # ==========================================
        # 3. ҚҰРАЛДАР (TOOLS - КІШІРЕЙТІЛДІ)
        # ==========================================
        tools_frame = QFrame()
        tools_frame.setStyleSheet("background-color: white; border-radius: 10px; border: 1px solid #E5E7EB;")
        tools_layout = QHBoxLayout(tools_frame)
        tools_layout.setContentsMargins(10, 5, 10, 5) 
        tools_layout.setSpacing(8)
        tools_layout.setAlignment(Qt.AlignLeft)

        tools_config = [
            ("fa5s.sync-alt",    "#455A64", "Жаңарту", None),            
            ("fa5s.warehouse",   "#00C853", "Тауарлар (F3)", "catalog"), 
            ("fa5s.edit",        "#2962FF", "Өзгерту", "edit"),          
            ("fa5s.trash-alt",   "#FF1744", "Жою", "delete"),            
            ("fa5s.print",       "#455A64", "Чек басу", "report"),        
            ("fa5s.dollar-sign", "#455A64", "Касса", None),               
            ("fa5s.shopping-cart","#455A64", "Сату", None),               
            ("fa5s.cog",         "#455A64", "Баптаулар", None)            
        ]
        
        for icon_code, color_hex, tooltip, action_type in tools_config:
            btn = QPushButton()
            
            # Батырма 35x35
            btn.setFixedSize(35, 35) 
            btn.setCursor(Qt.PointingHandCursor)
            
            try:
                icon = qta.icon(icon_code, color=color_hex)
                btn.setIcon(icon)
            except:
                btn.setText("?") 

            # Иконка 16x16
            btn.setIconSize(QSize(16, 16)) 
            btn.setToolTip(tooltip)

            if action_type == "catalog": btn.clicked.connect(self.open_catalog)
            if action_type == "edit":    btn.clicked.connect(self.edit_selected_product)
            if action_type == "delete":  btn.clicked.connect(self.delete_selected_product)
            if action_type == "report":  btn.clicked.connect(self.open_product_report)

            btn.setStyleSheet(f"""
                QPushButton {{ 
                    background-color: white; 
                    border: 1px solid #CFD8DC; 
                    border-radius: 6px; 
                }}
                QPushButton:hover {{ 
                    background-color: #F5F5F5; 
                    border: 1px solid {color_hex}; 
                }}
                QPushButton:pressed {{
                    background-color: #ECEFF1;
                }}
            """)
            tools_layout.addWidget(btn)

        content_layout.addWidget(tools_frame)

        # ==========================================
        # 4. ТАБЛИЦА
        # ==========================================
        self.table = QTableWidget()
        columns = ["№", "Тауар аты", "Артикул", "Саны", "Баға", "Жеңілдік", "Сомасы"]
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.setColumnWidth(0, 35)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        
        content_layout.addWidget(self.table)
        
        main_layout.addWidget(content_widget, 1)

        # ==========================================
        # 5. АСТЫҢҒЫ БАТЫРМАЛАР (FOOTER)
        # ==========================================
        footer_layout = QHBoxLayout()
        footer_layout.setSpacing(0)
        footer_layout.setContentsMargins(0, 0, 0, 0)

        btn_height = 50 
        font_style = "font-size: 14px; font-weight: bold; border: none; color: white;"

        # ОПЛАТИТЬ
        btn_pay = QPushButton("💰 Төлеу (F6)")
        btn_pay.clicked.connect(self.finish_sale)
        btn_pay.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        btn_pay.setFixedHeight(btn_height)
        btn_pay.setCursor(Qt.PointingHandCursor)
        btn_pay.setStyleSheet(f"background-color: #43A047; {font_style}")
        footer_layout.addWidget(btn_pay)

        # ТОВАРНЫЙ ОТЧЕТ
        btn_report = QPushButton("🖨 Тауар есебі")
        btn_report.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        btn_report.setFixedHeight(btn_height)
        btn_report.setCursor(Qt.PointingHandCursor)
        btn_report.setStyleSheet(f"background-color: #2962FF; {font_style}")
        btn_report.clicked.connect(self.open_product_report)
        footer_layout.addWidget(btn_report)

        # ВЫДАТЬ ИЗ КАССЫ
        btn_out = QPushButton("⬇ Кассадан шығару")
        btn_out.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        btn_out.setFixedHeight(btn_height)
        btn_out.setCursor(Qt.PointingHandCursor)
        btn_out.setStyleSheet(f"background-color: #EF6C00; {font_style}")
        footer_layout.addWidget(btn_out)

        # ОТЧЕТ ПО КАССЕ
        btn_cash_report = QPushButton("📄 Касса есебі")
        btn_cash_report.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        btn_cash_report.setFixedHeight(btn_height)
        btn_cash_report.setCursor(Qt.PointingHandCursor)
        btn_cash_report.setStyleSheet(f"background-color: #7E57C2; {font_style}")
        footer_layout.addWidget(btn_cash_report)

        main_layout.addLayout(footer_layout, 0)

    # --- ЛОГИКА ---

    def search_product(self):
        barcode = self.search_input.text().strip()
        if not barcode: return
        
        product = self.db.get_product_by_barcode(barcode)
        
        if product:
            self.add_to_cart(product)
            self.search_input.clear() 
            self.search_input.setFocus()
        else:
            QMessageBox.warning(self, "Қате", f"Штрихкод '{barcode}' табылмады немесе қалдығы 0!")
            self.search_input.selectAll()
            
    def open_catalog(self):
        dialog = WarehouseStateWindow(self.db, self)
        if dialog.exec() == 1: 
            product = dialog.selected_product
            if product:
                self.add_to_cart(product)

    def add_to_cart(self, product):
        p_id, p_name, p_art, p_bar, p_price, p_stock = product
        p_price = float(p_price) if p_price else 0.0
        
        for row, item in enumerate(self.cart_items):
            if item['id'] == p_id:
                if item['qty'] < p_stock:
                    new_qty = item['qty'] + 1
                    self.update_row_qty(row, new_qty)
                else:
                    QMessageBox.warning(self, "Шектеу", f"Қоймада барлығы {p_stock} дана бар.")
                return

        new_item = {'id': p_id, 'name': p_name, 'art': p_art, 'price': p_price, 'qty': 1, 'stock': p_stock}
        self.cart_items.append(new_item)
        self.render_row(len(self.cart_items) - 1, new_item)
        self.recalc_total()

    def render_row(self, row, item):
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
        self.table.setItem(row, 1, QTableWidgetItem(str(item['name'])))
        self.table.setItem(row, 2, QTableWidgetItem(str(item['art'])))
        
        sb_qty = QDoubleSpinBox()
        sb_qty.setRange(0.01, float(item['stock']))
        sb_qty.setValue(item['qty'])
        sb_qty.setDecimals(2)
        sb_qty.setAlignment(Qt.AlignCenter)
        sb_qty.setButtonSymbols(QAbstractSpinBox.NoButtons)
        sb_qty.setStyleSheet("border: none; background: transparent;")
        sb_qty.valueChanged.connect(lambda val, r=row: self.update_row_qty(r, val))
        self.table.setCellWidget(row, 3, sb_qty)
        
        self.table.setItem(row, 4, QTableWidgetItem(f"{item['price']:.2f}"))
        self.table.setItem(row, 5, QTableWidgetItem("0"))
        
        total = item['qty'] * item['price']
        self.table.setItem(row, 6, QTableWidgetItem(f"{total:.2f}"))

    def update_row_qty(self, row, qty):
        self.cart_items[row]['qty'] = qty
        total = qty * self.cart_items[row]['price']
        self.table.setItem(row, 6, QTableWidgetItem(f"{total:.2f}"))
        sb = self.table.cellWidget(row, 3) 
        if sb and abs(sb.value() - qty) > 0.001: 
            sb.blockSignals(True) 
            sb.setValue(qty)      
            sb.blockSignals(False) 
        self.recalc_total()

    def recalc_total(self):
        total_sum = sum(i['qty'] * i['price'] for i in self.cart_items)
        self.lbl_total.setText(f"{total_sum:.2f}")
        self.calculate_change()

    def calculate_change(self):
        try:
            total_text = self.lbl_total.text().replace(',', '.')
            total = float(total_text)
            received = self.inp_received.value()
            change = received - total
            if change < 0: change = 0
            self.lbl_change.setText(f"{change:.2f}")
        except:
            pass

    def clear_cart(self):
        self.cart_items = []
        self.table.setRowCount(0)
        self.recalc_total()
        self.inp_received.setValue(0)
        self.search_input.setFocus()

    def finish_sale(self):
        if not self.cart_items:
            QMessageBox.warning(self, "Бос", "Себет бос!")
            return
        total_text = self.lbl_total.text().replace(',', '.')
        total = float(total_text)
        received = self.inp_received.value()
        if received < total:
            QMessageBox.warning(self, "Қате", "Қаражат жеткіліксіз!")
            return
        if self.db.save_sale(self.cart_items, total):
            QMessageBox.information(self, "Сәтті", f"Сатылым аяқталды!\nҚайтарым: {self.lbl_change.text()}")
            self.clear_cart()
        else:
            QMessageBox.critical(self, "Қате", "Сатуды дерекқорға сақтау мүмкін болмады!")
            
    def edit_selected_product(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Назар аударыңыз", "Өзгерту үшін тізімнен тауарды таңдаңыз!")
            return
        if row < len(self.cart_items):
            p_id = self.cart_items[row]['id']
            dialog = ProductEditDialog(self.db, p_id, self)
            if dialog.exec() == 1:
                updated_prod = self.db.get_product_by_id(p_id)
                if updated_prod:
                    self.cart_items[row]['name'] = updated_prod[1]
                    self.cart_items[row]['art'] = updated_prod[2] if updated_prod[2] else ""
                    self.cart_items[row]['bar'] = updated_prod[3]
                    self.cart_items[row]['price'] = float(updated_prod[5])
                    self.render_row_update(row)
                    self.recalc_total()

    def render_row_update(self, row):
        item = self.cart_items[row]
        self.table.setItem(row, 1, QTableWidgetItem(str(item['name'])))
        self.table.setItem(row, 2, QTableWidgetItem(str(item['art'])))
        self.table.setItem(row, 4, QTableWidgetItem(f"{item['price']:.2f}"))
        total = item['qty'] * item['price']
        self.table.setItem(row, 6, QTableWidgetItem(f"{total:.2f}"))
        
    def delete_selected_product(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Назар аударыңыз", "Жойғыңыз келетін тауарды таңдаңыз!")
            return
        self.cart_items.pop(row)
        self.table.removeRow(row)
        for i in range(self.table.rowCount()):
            self.table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
        self.recalc_total()

    def open_product_report(self):
        selected_date = self.date_edit.date()
        dialog = ProductReportWindow(self.db, selected_date, self)
        dialog.exec()
        
    def open_return_window(self):
        dialog = ReturnWindow(self.db, self)
        dialog.exec()