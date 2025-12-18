from edit_product_window import ProductEditDialog
from warehouse_state_window import WarehouseStateWindow
from product_report_window import ProductReportWindow
from return_window import ReturnWindow
from PySide6.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QLineEdit, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QPushButton, QMessageBox, QFrame, 
                               QDateEdit, QAbstractItemView, QDoubleSpinBox, 
                               QGridLayout, QSizePolicy, QAbstractSpinBox, QApplication,
                               QTabWidget)
from PySide6.QtCore import Qt, QSize, QDate
from PySide6.QtGui import QIcon, QFont, QColor
import sys
import qtawesome as qta 

class SaleItemEditDialog(QDialog):
    """Кассадағы тауардың саны мен бағасын жылдам өзгерту терезесі"""
    def __init__(self, item_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Тауарды өңдеу")
        self.setFixedWidth(300)
        layout = QVBoxLayout(self)

        # Тауар аты (Тек көру үшін)
        layout.addWidget(QLabel(f"<b>Тауар:</b> {item_data['name']}"))
        
        # Саны
        layout.addWidget(QLabel("Саны:"))
        self.edit_qty = QDoubleSpinBox()
        self.edit_qty.setRange(0.01, float(item_data['stock']))
        self.edit_qty.setValue(item_data['qty'])
        layout.addWidget(self.edit_qty)

        # Бағасы
        layout.addWidget(QLabel("Бағасы:"))
        self.edit_price = QDoubleSpinBox()
        self.edit_price.setRange(0, 10000000)
        self.edit_price.setValue(item_data['price'])
        layout.addWidget(self.edit_price)

        # Жеңілдік (Скидка)
        layout.addWidget(QLabel("Жеңілдік (сомамен):"))
        self.edit_discount = QDoubleSpinBox()
        self.edit_discount.setRange(0, 1000000)
        self.edit_discount.setValue(0) # Әзірге 0
        layout.addWidget(self.edit_discount)

        # Батырмалар
        btns = QHBoxLayout()
        btn_save = QPushButton("Сақтау")
        btn_save.clicked.connect(self.accept)
        btn_save.setStyleSheet("background-color: #43A047; color: white; font-weight: bold; height: 30px;")
        
        btn_cancel = QPushButton("Болдырмау")
        btn_cancel.clicked.connect(self.reject)
        
        btns.addWidget(btn_save)
        btns.addWidget(btn_cancel)
        layout.addLayout(btns)

    def get_data(self):
        return {
            'qty': self.edit_qty.value(),
            'price': self.edit_price.value(),
            'discount': self.edit_discount.value()
        }

class SaleSession(QWidget):
    """Жеке сату сессиясы (әр вкладканың мазмұны)"""
    def __init__(self, db, shop_id, shop_name, parent_window):
        super().__init__()
        self.db = db
        self.shop_id = shop_id
        self.shop_name = shop_name
        self.parent_window = parent_window
        self.cart_items = []
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # 1. ТӨЛЕМ ПАНЕЛІ (Compact) - Дизайн сол қалпында
        pay_frame = QFrame()
        pay_frame.setStyleSheet("background-color: white; border-radius: 8px; border: 1px solid #E5E7EB;")
        pay_layout = QHBoxLayout(pay_frame)
        pay_layout.setContentsMargins(15, 8, 15, 8)
        pay_layout.setSpacing(15)

        pay_layout.addWidget(QLabel("Соңғы чек"))
        pay_layout.addStretch()

        input_style = "font-size: 16px; font-weight: bold; border: 1px solid #D1D5DB; color: black;"
        read_style = "font-size: 16px; font-weight: bold; background: #F3F4F6; border: 1px solid #D1D5DB; color: black;"

        pay_layout.addWidget(QLabel("Төлеуге"))
        self.lbl_total = QLineEdit("0.00")
        self.lbl_total.setReadOnly(True)
        self.lbl_total.setAlignment(Qt.AlignRight)
        self.lbl_total.setFixedWidth(130)
        self.lbl_total.setStyleSheet(read_style)
        pay_layout.addWidget(self.lbl_total)

        pay_layout.addWidget(QLabel("Алынды"))
        self.inp_received = QDoubleSpinBox()
        self.inp_received.setButtonSymbols(QAbstractSpinBox.NoButtons)
        self.inp_received.setRange(0, 1000000000)
        self.inp_received.setAlignment(Qt.AlignRight)
        self.inp_received.setFixedWidth(130)
        self.inp_received.setStyleSheet(input_style)
        self.inp_received.valueChanged.connect(self.calculate_change)
        pay_layout.addWidget(self.inp_received)

        pay_layout.addWidget(QLabel("Қайтарым"))
        self.lbl_change = QLineEdit("0.00")
        self.lbl_change.setReadOnly(True)
        self.lbl_change.setAlignment(Qt.AlignRight)
        self.lbl_change.setFixedWidth(130)
        self.lbl_change.setStyleSheet(read_style + "color: #059669;")
        pay_layout.addWidget(self.lbl_change)
        layout.addWidget(pay_frame)

        # 2. ТАБЛИЦА
        self.table = QTableWidget()
        columns = ["№", "Тауар аты", "Артикул", "Саны", "Баға", "Жеңілдік", "Сомасы"]
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.setColumnWidth(0, 35)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        layout.addWidget(self.table)

        # 3. АСТЫҢҒЫ БАТЫРМАЛАР (FOOTER)
        footer_layout = QHBoxLayout()
        footer_layout.setSpacing(0)
        footer_layout.setContentsMargins(0, 0, 0, 0)
        btn_height = 50 
        font_style = "font-size: 14px; font-weight: bold; border: none; color: white;"

        btn_pay = QPushButton("💰 Төлеу (F6)")
        btn_pay.clicked.connect(self.finish_sale)
        btn_pay.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        btn_pay.setFixedHeight(btn_height)
        btn_pay.setCursor(Qt.PointingHandCursor)
        btn_pay.setStyleSheet(f"background-color: #43A047; {font_style}")
        footer_layout.addWidget(btn_pay)

        layout.addLayout(footer_layout)

    def search_product(self, barcode):
        product = self.db.get_product_by_barcode(barcode, self.shop_id)
        if product:
            self.add_to_cart(product)
            return True
        return False

    def add_to_cart(self, product):
        p_id, p_name, p_art, p_bar, p_stock, p_price = product[:6]
        p_price = float(p_price) if p_price else 0.0
        p_stock = float(p_stock) if p_stock else 0.0
        
        for row, item in enumerate(self.cart_items):
            if item['id'] == p_id:
                if item['qty'] < p_stock:
                    self.update_row_qty(row, item['qty'] + 1)
                else:
                    QMessageBox.warning(self, "Шектеу", f"Қоймада барлығы {p_stock} дана бар.")
                return

        new_item = {'id': p_id, 'name': p_name, 'barcode': p_bar, 'art': p_art, 'price': p_price, 'qty': 1, 'stock': p_stock}
        self.cart_items.append(new_item)
        self.render_row(len(self.cart_items) - 1, new_item)
        self.recalc_total()

    def render_row(self, row, item):
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
        self.table.setItem(row, 1, QTableWidgetItem(str(item['name'])))
        self.table.setItem(row, 2, QTableWidgetItem(str(item['art'])))
        
        sb_qty = QDoubleSpinBox()
        sb_qty.setRange(0.01, float(item['stock']) if item['stock'] > 0 else 1000000)
        sb_qty.setValue(item['qty'])
        sb_qty.setDecimals(2)
        sb_qty.setAlignment(Qt.AlignCenter)
        sb_qty.setButtonSymbols(QAbstractSpinBox.NoButtons)
        sb_qty.setStyleSheet("border: none; background: transparent; color: black;")
        sb_qty.valueChanged.connect(lambda val, r=row: self.update_row_qty(r, val))
        self.table.setCellWidget(row, 3, sb_qty)
        
        self.table.setItem(row, 4, QTableWidgetItem(f"{item['price']:.2f}"))
        self.table.setItem(row, 5, QTableWidgetItem("0"))
        self.table.setItem(row, 6, QTableWidgetItem(f"{(item['qty'] * item['price']):.2f}"))

    def update_row_qty(self, row, qty):
        self.cart_items[row]['qty'] = qty
        total = qty * self.cart_items[row]['price']
        self.table.setItem(row, 6, QTableWidgetItem(f"{total:.2f}"))
        sb = self.table.cellWidget(row, 3)
        if sb:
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
            total = float(self.lbl_total.text().replace(',', '.'))
            received = self.inp_received.value()
            self.lbl_change.setText(f"{max(0, received - total):.2f}")
        except: pass

    def finish_sale(self):
        if not self.cart_items:
            QMessageBox.warning(self, "Бос", "Себет бос!")
            return
        total = float(self.lbl_total.text().replace(',', '.'))
        if self.inp_received.value() < total:
            QMessageBox.warning(self, "Қате", "Қаражат жеткіліксіз!")
            return
            
        success, check_num = self.db.save_sale(self.shop_id, "Админ", "Қолма-қол", self.cart_items, total)
        if success:
            QMessageBox.information(self, "Сәтті", f"Сатылым аяқталды! Чек: {check_num}")
            self.parent_window.close_current_tab()
        else:
            QMessageBox.critical(self, "Қате", f"Сақтау қатесі: {check_num}")

class CashRegisterWindow(QDialog):
    def __init__(self, db, shop_name="Негізгі", shop_id=1, parent=None):
        super().__init__(parent)
        self.db = db
        self.shop_id = shop_id
        self.shop_name = shop_name
        self.setWindowTitle(f"Касса - {shop_name}")
        self.setWindowFlags(Qt.Window | Qt.WindowMaximizeButtonHint | Qt.WindowMinimizeButtonHint | Qt.WindowCloseButtonHint)
        self.showMaximized() 
        
        # === ГЛОБАЛЬНЫЕ СТИЛИ (Дизайн сол қалпында) ===
        self.setStyleSheet("""
            QWidget { background-color: #F0F2F5; font-family: 'Segoe UI', Arial, sans-serif; color: black; }
            QLineEdit, QDateEdit, QDoubleSpinBox { background-color: white; color: black; border: 1px solid #D1D5DB; border-radius: 4px; padding: 2px 5px; font-size: 13px; }
            QLineEdit:focus, QDateEdit:focus, QDoubleSpinBox:focus { border: 1px solid #2196F3; }
            QLabel { color: #374151; font-size: 13px; }
            QTableWidget { background-color: white; color: black; border: none; gridline-color: #E5E7EB; font-size: 13px; }
            QHeaderView::section { background-color: #F9FAFB; color: #374151; font-weight: bold; border: none; padding: 5px; border-bottom: 2px solid #E5E7EB; }
            QTabWidget::pane { border-top: 2px solid #D1D5DB; }
            QTabBar::tab { background: #E5E7EB; padding: 10px 30px; margin-right: 2px; border-top-left-radius: 4px; border-top-right-radius: 4px; color: black; }
            QTabBar::tab:selected { background: white; font-weight: bold; }
        """)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 1. ЖОҒАРҒЫ ПАНЕЛЬ (Search)
        top_widget = QWidget()
        top_widget.setFixedHeight(110)
        top_layout = QVBoxLayout(top_widget)
        
        search_bar = QHBoxLayout()
        search_bar.addWidget(QLabel("Іздеу:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Штрих-код...")
        self.search_input.setFixedHeight(30)
        self.search_input.returnPressed.connect(self.handle_search)
        search_bar.addWidget(self.search_input, 2)
        
        btn_close = QPushButton("✕")
        btn_close.setFixedSize(40, 30)
        btn_close.clicked.connect(self.close)
        btn_close.setStyleSheet("background-color: #B71C1C; color: white; border-radius: 4px; font-weight: bold;")
        search_bar.addWidget(btn_close)
        top_layout.addLayout(search_bar)

        # 2. TOOLS
        tools_layout = QHBoxLayout()
        tools_config = [
            ("fa5s.sync-alt",    "#455A64", "Жаңарту", "refresh"),            
            ("fa5s.warehouse",   "#00C853", "Тауарлар (F3)", "catalog"), 
            ("fa5s.edit",        "#2962FF", "Өзгерту", "edit"),          
            ("fa5s.trash-alt",   "#FF1744", "Жою", "delete"),            
            ("fa5s.print",       "#455A64", "Чек басу", "report"),
            ("fa5s.undo",        "#FF9800", "Қайтару (Возврат)", "return"),        
            ("fa5s.shopping-cart","#2962FF", "Жаңа сату (Таб)", "new_tab"), 
        ]
        
        for icon_code, color_hex, tooltip, action_type in tools_config:
            btn = QPushButton()
            btn.setFixedSize(40, 40)
            btn.setIcon(qta.icon(icon_code, color=color_hex))
            btn.setToolTip(tooltip)
            btn.setStyleSheet("background-color: white; border: 1px solid #ccc; border-radius: 6px;")
            if action_type == "new_tab": btn.clicked.connect(self.add_new_sale_tab)
            elif action_type == "catalog": btn.clicked.connect(self.open_catalog)
            elif action_type == "edit": btn.clicked.connect(self.edit_selected_product)
            elif action_type == "delete": btn.clicked.connect(self.delete_selected_product)
            elif action_type == "report": btn.clicked.connect(self.open_product_report)
            elif action_type == "return": btn.clicked.connect(self.open_return_window)
            tools_layout.addWidget(btn)
        tools_layout.addStretch()
        top_layout.addLayout(tools_layout)
        main_layout.addWidget(top_widget)

        # 3. ВКЛАДКАЛАР
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab_index)
        main_layout.addWidget(self.tabs)

        self.add_new_sale_tab()
        self.search_input.setFocus()

    def add_new_sale_tab(self):
        new_sale = SaleSession(self.db, self.shop_id, self.shop_name, self)
        idx = self.tabs.addTab(new_sale, f"Сату #{self.tabs.count() + 1}")
        self.tabs.setCurrentIndex(idx)
        self.search_input.setFocus()

    def handle_search(self):
        barcode = self.search_input.text().strip()
        if not barcode: return
        current = self.tabs.currentWidget()
        if current and current.search_product(barcode):
            self.search_input.clear()

    def close_current_tab(self):
        if self.tabs.count() > 1:
            self.tabs.removeTab(self.tabs.currentIndex())
        else:
            current = self.tabs.currentWidget()
            if current:
                current.cart_items = []
                current.table.setRowCount(0)
                current.recalc_total()

    def close_tab_index(self, index):
        if self.tabs.count() > 1: self.tabs.removeTab(index)

    def open_catalog(self):
        dialog = WarehouseStateWindow(self.db, self)
        if dialog.exec() == 1:
            prod = dialog.selected_product
            if prod and self.tabs.currentWidget():
                self.tabs.currentWidget().add_to_cart(prod)

    def edit_selected_product(self):
        """Ағымдағы себеттегі тауар мәліметтерін жылдам өзгерту"""
        current = self.tabs.currentWidget()
        if not current: return
        
        row = current.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Ескерту", "Өзгерту үшін тауарды таңдаңыз!")
            return

        item_data = current.cart_items[row]
        
        dialog = SaleItemEditDialog(item_data, self)
        if dialog.exec() == QDialog.Accepted:
            new_values = dialog.get_data()
            
            current.cart_items[row]['qty'] = new_values['qty']
            current.cart_items[row]['price'] = new_values['price']

            current.update_row_qty(row, new_values['qty']) 
            current.table.setItem(row, 4, QTableWidgetItem(f"{new_values['price']:.2f}"))
            current.table.setItem(row, 5, QTableWidgetItem(f"{new_values['discount']:.2f}"))
            current.recalc_total()

    def delete_selected_product(self):
        current = self.tabs.currentWidget()
        if current:
            row = current.table.currentRow()
            if row >= 0:
                current.cart_items.pop(row)
                current.table.removeRow(row)
                current.recalc_total()

    def open_product_report(self):
        ProductReportWindow(self.db, QDate.currentDate(), self).exec()
        
    def open_return_window(self):
        """Қайтару (Возврат) терезесін ашу"""
        try:
            # ReturnWindow - бұл импортталған класс
            dialog = ReturnWindow(self.db, self)
            dialog.exec()
        except Exception as e:
            QMessageBox.critical(self, "Қате", f"Қайтару терезесін ашу мүмкін емес: {e}")