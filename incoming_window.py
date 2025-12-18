import sys
import os
from database import Database
from product_window import IncomingProductDialog
from incoming_details import IncomingDetailsDialog
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QPushButton, QLineEdit, QTableWidget, 
                               QTableWidgetItem, QFrame, QHeaderView, QAbstractItemView, QComboBox,
                               QMessageBox, QListView)
from PySide6.QtCore import Qt, QSize, QDate
from PySide6.QtGui import QIcon, QFont, QColor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

class IncomingWindow(QWidget):
    def __init__(self, db, shop_id, parent=None):
        super().__init__()
        self.setWindowTitle("Тауар кірісі")
        self.resize(1200, 700)
        self.db = db            
        self.shop_id = shop_id
        self.setStyleSheet("background-color: #FFFFFF;")
        self.current_doc_id = None
        self.is_dialog_open = False
        self.copied_data = None
        self.is_paste_mode = False
        self.is_delete_mode = False
        self.products = []
        self.doc_data = None          
        
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        self.setup_header()
        self.setup_supplier_section()
        self.setup_toolbar()
        self.setup_table()
        self.setup_footer()
        
        self.lbl_location = QLabel("Қабылдау орны:")
        self.lbl_location.setStyleSheet("color: black; font-weight: bold;")
        
        self.combo_location = QComboBox()
        self.combo_location.setView(QListView()) 
        self.combo_location.setStyleSheet("""
            QComboBox { background-color: white; color: black; border: 1px solid #ccc; padding: 5px; }
            QComboBox QAbstractItemView { background-color: white; color: black; selection-background-color: #ddd; }
        """)
        
        self.load_locations()
        self.is_document_created = False

    def get_icon(self, folder, name):
        path = os.path.join(ASSETS_DIR, folder, name)
        if os.path.exists(path):
            return QIcon(path)
        return None 

    def setup_header(self):
        header = QFrame()
        header.setStyleSheet("background-color: #9CA3AF; border-bottom: 1px solid #888;") 
        header.setFixedHeight(50)
        layout = QHBoxLayout(header)
        layout.setContentsMargins(20, 0, 20, 0)

        title_icon = QLabel()
        
        title = QLabel("Тауар кірісі")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title.setStyleSheet("color: white;")
        
        layout.addWidget(title_icon)
        layout.addWidget(title)
        layout.addStretch()

        close_btn = QPushButton("✕")
        close_btn.setFixedSize(30, 30)
        close_btn.clicked.connect(self.close)
        close_btn.setStyleSheet("color: white; font-size: 16px; border: none; background: transparent;")
        layout.addWidget(close_btn)
        
        self.main_layout.addWidget(header)

    def setup_supplier_section(self):
        frame = QFrame()
        frame.setStyleSheet("background-color: #EBF0F5;") 
        frame.setFixedHeight(60)
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(20, 10, 20, 10)

        lbl = QLabel("Жеткізуші:")
        lbl.setStyleSheet("font-size: 16px; color: #000000; font-weight: bold;")
        
        self.supplier_label = QLabel("...") 
        self.supplier_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.supplier_label.setStyleSheet("color: #000000; margin-left: 10px;")
        
        layout.addWidget(lbl)
        layout.addWidget(self.supplier_label) 
        layout.addStretch()

        self.main_layout.addWidget(frame)
        
    def on_edit_clicked(self):
        row = self.table.currentRow()
        if row < 0:
            print("Өңдеу үшін қатарды таңдаңыз!")
            return

        item_num = self.table.item(row, 0)
        product_index = item_num.data(Qt.UserRole)
        
        if product_index is None or product_index < 0 or product_index >= len(self.products):
            print("Қате: Тауар жадтан табылмады.")
            return

        product_data = self.products[product_index]

        dialog = IncomingProductDialog(product_data=product_data)
        
        if dialog.exec() == 1:
            updated_data = dialog.get_data()
            self.products[product_index] = updated_data
            
            print(f"Тауар жаңартылды: {updated_data['name']}")
            self.refresh_table()

    def setup_toolbar(self):
        toolbar = QFrame()
        toolbar.setStyleSheet("background-color: #F9FAFB; border-bottom: 1px solid #E5E7EB;")
        toolbar.setFixedHeight(50)
        layout = QHBoxLayout(toolbar)
        layout.setContentsMargins(15, 5, 15, 5)
        layout.setSpacing(10)

        search = QLineEdit()
        search.setPlaceholderText("Іздеу...")
        search.setFixedWidth(200)
        search.setFixedHeight(32)
        search.setStyleSheet("""
            QLineEdit { border: 1px solid #D1D5DB; border-radius: 4px; padding-left: 5px; background: white; }
        """)
        layout.addWidget(search)
        
        self.btn_add = QPushButton()
        self.btn_add.setFixedSize(32, 32)
        icon = self.get_icon("incoming", "add.png")
        if icon: self.btn_add.setIcon(icon)
        else: self.btn_add.setText("+")
        self.btn_add.clicked.connect(self.on_plus_clicked)
        self.btn_add.setStyleSheet("border: none; background: transparent; color: #10B981; font-size: 20px; font-weight: bold;")
        layout.addWidget(self.btn_add)

        self.btn_copy = QPushButton()
        self.btn_copy.setFixedSize(32, 32)
        icon_copy = self.get_icon("incoming", "copy.png")
        if icon_copy: self.btn_copy.setIcon(icon_copy)
        else: self.btn_copy.setText("❐")
        self.btn_copy.setToolTip("Қатарды көшіру")
        self.btn_copy.setStyleSheet("border: none; background: transparent; color: #4B5563; font-size: 16px; border-radius: 4px;")
        self.btn_copy.clicked.connect(self.on_copy_paste_clicked)
        layout.addWidget(self.btn_copy)

        self.btn_edit = QPushButton()
        self.btn_edit.setFixedSize(32, 32)
        icon_edit = self.get_icon("incoming", "edit.png")
        if icon_edit: self.btn_edit.setIcon(icon_edit)
        else: self.btn_edit.setText("✎")
        self.btn_edit.clicked.connect(self.on_edit_clicked)
        self.btn_edit.setStyleSheet("border: none; background: transparent; color: #4B5563; font-size: 16px; border-radius: 4px;")
        layout.addWidget(self.btn_edit)

        self.btn_delete = QPushButton()
        self.btn_delete.setFixedSize(32, 32)
        icon_del = self.get_icon("incoming", "delete.png")
        if icon_del: self.btn_delete.setIcon(icon_del)
        else: self.btn_delete.setText("🗑")
        self.btn_delete.setToolTip("Тауарларды жою")
        self.btn_delete.setStyleSheet("border: none; background: transparent; color: #EF4444; font-size: 16px; border-radius: 4px;")
        self.btn_delete.clicked.connect(self.on_delete_clicked)
        layout.addWidget(self.btn_delete)
        
        self.btn_save_toolbar = QPushButton()
        self.btn_save_toolbar.setFixedSize(32, 32)
        icon_save = self.get_icon("incoming", "save_icon.png")
        if icon_save: self.btn_save_toolbar.setIcon(icon_save)
        else: self.btn_save_toolbar.setText("💾")
        self.btn_save_toolbar.setToolTip("Құжатты сақтау")
        self.btn_save_toolbar.setStyleSheet("border: none; background: transparent; color: #4B5563; font-size: 16px; border-radius: 4px;")
        
        self.btn_save_toolbar.clicked.connect(self.on_save_clicked)
        
        layout.addWidget(self.btn_save_toolbar)

        layout.addStretch()
        self.main_layout.addWidget(toolbar)
        
    def on_delete_clicked(self):
        if not self.is_delete_mode:
            self.is_delete_mode = True
            
            self.btn_delete.setStyleSheet("background-color: #FEE2E2; border: 1px solid #EF4444; border-radius: 4px;")
            
            self.table.insertColumn(0)
            self.table.setHorizontalHeaderItem(0, QTableWidgetItem("Таңдау"))
            self.table.setColumnWidth(0, 50)
            
            for row in range(self.table.rowCount()):
                checkbox_item = QTableWidgetItem()
                checkbox_item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
                checkbox_item.setCheckState(Qt.Unchecked)
                self.table.setItem(row, 0, checkbox_item)
                
        else:
            indices_to_delete = []
            
            for row in range(self.table.rowCount()):
                if self.table.item(row, 0).checkState() == Qt.Checked:
                    item_with_data = self.table.item(row, 1)
                    
                    index = item_with_data.data(Qt.UserRole)
                    if index is not None:
                        indices_to_delete.append(index)
            
            if not indices_to_delete:
                self.exit_delete_mode()
                return

            msg = QMessageBox()
            msg.setWindowTitle("Жою")
            msg.setText(f"Таңдалған тауарлар: {len(indices_to_delete)}")
            msg.setInformativeText("Оларды тізімнен жою керек пе?")
            msg.setIcon(QMessageBox.Warning)
            
            msg.setStyleSheet("""
                QMessageBox { background-color: white; }
                QLabel { color: black; font-size: 14px; }
                QPushButton { color: white; background-color: #DC2626; border-radius: 4px; padding: 5px 15px; }
                QPushButton:hover { background-color: #B91C1C; }
            """)
            
            btn_yes = msg.addButton("Жою", QMessageBox.YesRole)
            btn_no = msg.addButton("Болдырмау", QMessageBox.NoRole)
            msg.exec()

            if msg.clickedButton() == btn_yes:
                for index in sorted(indices_to_delete, reverse=True):
                    if 0 <= index < len(self.products):
                        del self.products[index]
                
                print(f"{len(indices_to_delete)} тауар жойылды.")
                
                self.refresh_table() 
                self.exit_delete_mode()
            else:
                self.exit_delete_mode()

    def exit_delete_mode(self):
        if self.is_delete_mode:
            self.is_delete_mode = False
            self.table.removeColumn(0) 
            
            self.btn_delete.setStyleSheet("border: none; background: transparent; color: #EF4444; font-size: 16px; border-radius: 4px;")

    def on_plus_clicked(self):
        if self.is_dialog_open: return
        self.is_dialog_open = True

        try:
            if not self.doc_data:
                dialog = IncomingDetailsDialog()
                if dialog.exec() == 1:
                    self.doc_data = dialog.get_data()
                    
                    supplier_name = self.doc_data.get('supplier', 'Белгісіз')
                    self.supplier_label.setText(supplier_name)
                    print("Тақырып құрылды (жадта):", supplier_name)
            
            else:
                self.open_add_product_dialog()

        except Exception as e:
            print(f"Қате: {e}")
        finally:
            self.is_dialog_open = False
            
    def open_header_dialog(self):
        self.header_dialog = IncomingDetailsDialog()
        self.header_dialog.data_saved.connect(self.on_document_created)
        self.header_dialog.exec()
        
    def on_document_created(self, doc_id, supplier_name):
        self.current_doc_id = doc_id 
        self.supplier_label.setText(supplier_name)
        print(f"{doc_id} құжатымен жұмыс істелуде")
        
    def update_supplier_info(self, supplier_name):
        self.supplier_label.setText(supplier_name)
        self.is_document_created = True
        print(f"Құжат құрылды. Жеткізуші: {supplier_name}.")

    
    def open_add_product_dialog(self):
        dialog = IncomingProductDialog() 
        if dialog.exec() == 1:
            self.products.append(dialog.get_data())
            self.refresh_table()
            
            if hasattr(self, 'count_lbl'):
                row_count = self.table.rowCount()
                self.count_lbl.setText(f"Тауарлар: {row_count}")
    
    def add_tool_btn(self, layout, icon_name, fallback_text, color=None, text_btn=False):
        btn = QPushButton()
        btn.setFixedSize(32, 32)
        
        icon = self.get_icon("incoming", icon_name)
        
        if icon:
            btn.setIcon(icon)
            btn.setIconSize(QSize(20, 20))
        else:
            btn.setText(fallback_text) 
            if text_btn:
                btn.setFont(QFont("Arial", 8, QFont.Bold))

        text_color = color if color else "#4B5563"
        btn.setStyleSheet(f"""
            QPushButton {{
                border: none;
                background: transparent;
                color: {text_color};
                font-size: 16px;
                border-radius: 4px;
            }}
            QPushButton:hover {{ background-color: #E5E7EB; }}
        """)
        layout.addWidget(btn)

    def add_vertical_line(self, layout):
        line = QFrame()
        line.setFrameShape(QFrame.VLine)
        line.setStyleSheet("border: none; background-color: #D1D5DB;")
        line.setFixedWidth(1)
        line.setFixedHeight(20)
        layout.addWidget(line)

    def setup_table(self):
        self.table = QTableWidget()
        columns = [
            "№", "Тауар атауы", "Артикул", "Штрих-код", "Саны", "Өлш. бірл.",
            "Жеткізуші\nбағасы", "Жеткізуші\nсомасы", "Сату\nбағасы", "Сомасы", "Жеткізуші", "Бағасы"
        ]
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Interactive)
        header.setStretchLastSection(True)
        header.setDefaultSectionSize(100)
        header.setStyleSheet("""
            QHeaderView::section {
                background-color: #E5E7EB;
                color: #000000;
                font-weight: bold;
                border: 1px solid #D1D5DB;
                padding: 5px;
            }
        """)

        self.table.setStyleSheet("""
            QTableWidget { 
                border: none; 
                gridline-color: #E5E7EB; 
                color: #000000;
                background-color: #FFFFFF; 
            }
            QTableWidget::item { 
                padding: 5px; 
                color: #000000;
            }
        """)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(True)
        
        self.main_layout.addWidget(self.table)

    def setup_footer(self):
        footer = QFrame()
        footer.setFixedHeight(60)
        footer.setStyleSheet("background-color: #F9FAFB; border-top: 1px solid #E5E7EB;")
        layout = QHBoxLayout(footer)
        layout.setContentsMargins(20, 10, 20, 10)

        self.count_lbl = QLabel("Тауарлар: 0")
        self.count_lbl.setFont(QFont("Segoe UI", 12))
        self.count_lbl.setStyleSheet("color: black;") 
        layout.addWidget(self.count_lbl)

        layout.addStretch()

        btn_close = QPushButton("Жабу")
        btn_close.setFixedSize(120, 35)
        btn_close.clicked.connect(self.close)
        btn_close.setStyleSheet("""
            QPushButton { background-color: #DC2626; color: white; border-radius: 4px; font-weight: bold; border: none; }
            QPushButton:hover { background-color: #B91C1C; }
        """)
        layout.addWidget(btn_close)

        btn_save = QPushButton("Сақтау")
        btn_save.setFixedSize(120, 35)
        btn_save.setStyleSheet("""
            QPushButton { background-color: #10B981; color: white; border-radius: 4px; font-weight: bold; border: none; }
            QPushButton:hover { background-color: #059669; }
        """)
        btn_save.clicked.connect(self.on_save_clicked)
        layout.addWidget(btn_save)

        self.main_layout.addWidget(footer)
        
    def on_save_clicked(self):
        if not self.products:
            QMessageBox.warning(self, "Қате", "Тауарлар тізімі бос!")
            return

        if hasattr(self, 'combo_location'):
            location_id = self.combo_location.currentData()
            location_name = self.combo_location.currentText()
        else:
            location_id = 0 
            location_name = "Негізгі қойма"

        if location_id is None: location_id = 0

        if hasattr(self, 'combo_supplier'):
            supplier_id = self.combo_supplier.currentData()
        else:
            supplier_id = 0 

        if hasattr(self, 'date_edit'):
            doc_date = self.date_edit.date().toString("yyyy-MM-dd")
        else:
            import datetime
            doc_date = datetime.date.today().strftime("%Y-%m-%d")

        if hasattr(self, 'inp_doc_num'):
            doc_num = self.inp_doc_num.text().strip()
        else:
            doc_num = "Б/Н"
        
        if not doc_num: doc_num = "Б/Н"

        note = f"{location_name} орнына кіріс"

        try:
            if self.db.add_incoming_doc(supplier_id, doc_date, doc_num, note, self.products, location_id):
                
                msg = QMessageBox(self)
                msg.setWindowTitle("Сәтті")
                msg.setText(f"Кіріс сәтті сақталды: {location_name}!")
                msg.setIcon(QMessageBox.Information)
                msg.setStyleSheet("background-color: white; color: black;")
                msg.exec()

                self.products = []
                self.refresh_table()
                if hasattr(self, 'inp_doc_num'): self.inp_doc_num.clear()
                
            else:
                QMessageBox.critical(self, "Қате", "ДҚ-ға сақтау мүмкін болмады")

        except Exception as e:
            print(f"Сақтау қатесі: {e}")
            QMessageBox.critical(self, "Қате", str(e))
        
        
    def refresh_table(self):
        self.table.setRowCount(0)
        
        for row_idx, p in enumerate(self.products):
            self.table.insertRow(row_idx)
            
            item_num = QTableWidgetItem(str(row_idx + 1))
            item_num.setData(Qt.UserRole, row_idx) 
            self.table.setItem(row_idx, 0, item_num)

            self.table.setItem(row_idx, 1, QTableWidgetItem(str(p['name'])))
            self.table.setItem(row_idx, 2, QTableWidgetItem(str(p['article'])))
            self.table.setItem(row_idx, 3, QTableWidgetItem(str(p['barcode'])))
            self.table.setItem(row_idx, 4, QTableWidgetItem(str(p['qty'])))
            self.table.setItem(row_idx, 5, QTableWidgetItem("шт"))
            
            p_in = float(p['price_in'])
            qty = int(p['qty'])
            p_out = float(p['price_out'])
            
            self.table.setItem(row_idx, 6, QTableWidgetItem(f"{p_in:.2f}"))
            self.table.setItem(row_idx, 7, QTableWidgetItem(f"{p_in * qty:.2f}"))
            self.table.setItem(row_idx, 8, QTableWidgetItem(f"{p_out:.2f}"))
            self.table.setItem(row_idx, 9, QTableWidgetItem(f"{p_out * qty:.2f}"))
            
            supplier = self.supplier_label.text().replace("...", "")
            self.table.setItem(row_idx, 10, QTableWidgetItem(supplier))
            self.table.setItem(row_idx, 11, QTableWidgetItem(f"{p_in:.2f}"))

        if hasattr(self, 'count_lbl'):
            self.count_lbl.setText(f"Тауарлар: {len(self.products)}")
                
                
    def on_copy_paste_clicked(self):
        if not self.is_paste_mode:
            row = self.table.currentRow()
            if row < 0:
                print("Көшіру үшін қатарды таңдаңыз!")
                return

            try:
                self.copied_data = {
                    'name': self.table.item(row, 1).text(),
                    'article': self.table.item(row, 2).text(),
                    'barcode': self.table.item(row, 3).text(),
                    'qty': int(float(self.table.item(row, 4).text())), 
                    'price_in': float(self.table.item(row, 6).text()),
                    'price_out': float(self.table.item(row, 8).text())
                }
                
                if self.copied_data['price_in'] > 0:
                    markup = ((self.copied_data['price_out'] - self.copied_data['price_in']) / self.copied_data['price_in']) * 100
                    self.copied_data['markup'] = round(markup, 2)
                else:
                    self.copied_data['markup'] = 0

                print(f"Көшірілді: {self.copied_data['name']}")

                self.is_paste_mode = True
                
                icon_paste = self.get_icon("incoming", "paste.png")
                if icon_paste:
                    self.btn_copy.setIcon(icon_paste)
                    self.btn_copy.setToolTip("Тауарды кірістіру")
                else:
                    self.btn_copy.setText("📋") 
                
                self.btn_copy.setStyleSheet("background-color: #DBEAFE; border: 1px solid #3B82F6; border-radius: 4px;")

            except Exception as e:
                print(f"Көшіру кезіндегі қате: {e}")

        else:
            if self.copied_data:
                try:
                    new_product = self.copied_data.copy() 
                    self.products.append(new_product)
                    
                    print("Тауар тізімге кірістірілді!")
                    self.refresh_table()

                    self.is_paste_mode = False
                    self.copied_data = None
                    
                    icon_copy = self.get_icon("incoming", "copy.png")
                    if icon_copy: self.btn_copy.setIcon(icon_copy)
                    else: self.btn_copy.setText("❐")
                    
                    self.btn_copy.setToolTip("Қатарды көшіру")
                    self.btn_copy.setStyleSheet("border: none; background: transparent; color: #4B5563; font-size: 16px; border-radius: 4px;")
                    
                except Exception as e:
                    print(f"Кірістіру кезіндегі қате: {e}")
                    
    def load_locations(self):
        self.combo_location.clear()
        
        try:
            locations = self.db.get_locations() 
        except AttributeError:
            locations = []

        if not locations:
            self.combo_location.addItem("Негізгі қойма", 0)
        else:
            for loc_id, loc_name in locations:
                self.combo_location.addItem(loc_name, loc_id)
                    
    

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = IncomingWindow()
    window.show()
    sys.exit(app.exec())