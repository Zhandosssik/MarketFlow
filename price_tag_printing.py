from io import BytesIO  
import barcode         
from barcode.writer import ImageWriter
from PySide6.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QLineEdit, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QPushButton, QSizePolicy, QMessageBox,
                               QMenu, QAbstractItemView, QSpinBox, QFrame)
from PySide6.QtCore import Qt, QSize

from PySide6.QtGui import QIcon, QPixmap, QPainter, QFont, QPen, QColor, QAction, QImage
from PySide6.QtPrintSupport import QPrinter, QPrintDialog


from PySide6.QtPrintSupport import QPrinter, QPrintDialog

class PriceTagPreviewDialog(QDialog):
    def __init__(self, item_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Баға белгісін алдын ала қарау")
        self.setFixedSize(500, 450) 
        self.setStyleSheet("QDialog { background-color: white; }")
        
        self.item_data = item_data
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        self.tag_container = QFrame()
        self.tag_container.setFixedSize(300, 200)
        self.tag_container.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 2px solid black;
                border-radius: 0px;
            }
            QLabel { border: none; color: black; }
        """)
        
        tag_layout = QVBoxLayout(self.tag_container)
        tag_layout.setContentsMargins(10, 10, 10, 10)
        tag_layout.setSpacing(2)


        name_lbl = QLabel(item_data['name'])
        name_lbl.setWordWrap(True)
        name_lbl.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        name_lbl.setFont(QFont("Arial", 12, QFont.Bold))
        name_lbl.setFixedHeight(50)
        tag_layout.addWidget(name_lbl)


        art_lbl = QLabel(f"Артикул: {item_data['articul']}")
        art_lbl.setFont(QFont("Arial", 10))
        tag_layout.addWidget(art_lbl)

        barcode_value = item_data['barcode']

        barcode_img_lbl = QLabel()
        barcode_img_lbl.setAlignment(Qt.AlignCenter)

        try:

            if len(barcode_value) in [12, 13]:
                code_class = barcode.get_barcode_class('ean13')
            else:
                code_class = barcode.get_barcode_class('code128')

            writer = ImageWriter()

            writer.set_options({'module_height': 10.0, 'module_width': 0.3, 'text_distance': 3.0})
            
            my_barcode = code_class(barcode_value, writer=writer)
            

            buffer = BytesIO()
            my_barcode.write(buffer) 
            
            qimg = QImage.fromData(buffer.getvalue())
            pixmap = QPixmap.fromImage(qimg)
            
            pixmap = pixmap.scaled(260, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            barcode_img_lbl.setPixmap(pixmap)
            
        except Exception as e:
            print(f"Штрих-код қатесі: {e}")
            barcode_img_lbl.setText(f"ҚАТЕ: {barcode_value}")
        
        tag_layout.addWidget(barcode_img_lbl)

        price_lbl = QLabel(f"{item_data['price']} ₸") 
        price_lbl.setAlignment(Qt.AlignRight | Qt.AlignBottom)
        price_lbl.setFont(QFont("Arial", 20, QFont.Bold))
        tag_layout.addWidget(price_lbl)

        layout.addWidget(self.tag_container, alignment=Qt.AlignCenter)

        info_lbl = QLabel(f"Басып шығарылады: {item_data['count']} дана")
        info_lbl.setStyleSheet("color: #555;")
        info_lbl.setAlignment(Qt.AlignCenter)
        layout.addWidget(info_lbl)

        layout.addStretch()

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        btn_cancel = QPushButton("Болдырмау")
        btn_cancel.setFixedSize(120, 40)
        btn_cancel.clicked.connect(self.reject)
        btn_cancel.setStyleSheet("background-color: #6c757d; color: white; border-radius: 5px;")

        btn_print = QPushButton(" Басып шығару")
        btn_print.setIcon(QIcon("assets/print_icon.png"))
        btn_print.setFixedSize(150, 40)
        btn_print.clicked.connect(self.start_system_print)
        btn_print.setStyleSheet("background-color: #0d6efd; color: white; border-radius: 5px;")

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_print)
        layout.addLayout(btn_layout)

    def start_system_print(self):
        printer = QPrinter(QPrinter.HighResolution)
        dialog = QPrintDialog(printer, self)
        if dialog.exec() == QPrintDialog.Accepted:
            self.print_tags(printer)
            self.accept()

    def print_tags(self, printer):
        painter = QPainter(printer)
        page_rect = printer.pageRect(QPrinter.DevicePixel)
        
        scale_factor = 4 
        tag_width = 300 * scale_factor
        tag_height = 200 * scale_factor
        
        x = 0
        y = 0
        count = self.item_data['count']
        
        for i in range(count):
            pixmap = self.tag_container.grab()
            
            painter.drawPixmap(x, y, tag_width, tag_height, pixmap)
            
            y += tag_height + 50 
            
            if y > page_rect.height() - tag_height:
                printer.newPage()
                y = 0
        
        painter.end()


class PriceTagPrintingWindow(QWidget):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Баға белгілерін басу")
        self.db = db
    
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20) 
        main_layout.setSpacing(15)
        
        header_layout = QHBoxLayout()
        
        title_lbl = QLabel("Баға белгілерін басу")
        title_lbl.setStyleSheet("font-size: 24px; font-weight: bold; color: #333;")
        header_layout.addWidget(title_lbl)
        
        header_layout.addStretch()
        
        btn_refresh = QPushButton(" Жаңарту")
        btn_refresh.clicked.connect(self.load_data)
        btn_refresh.setFixedSize(120, 35)
        btn_refresh.setCursor(Qt.PointingHandCursor)
        btn_refresh.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50; color: white; border: none; 
                border-radius: 5px; font-size: 14px; font-weight: bold;
            }
            QPushButton:hover { background-color: #45a049; }
        """)
        header_layout.addWidget(btn_refresh)
        main_layout.addLayout(header_layout)
        
        search_container = QWidget()
        search_container.setStyleSheet("background-color: white; border-radius: 5px; border: 1px solid #E0E0E0;")
        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(10, 5, 10, 5)
        
        search_icon = QLabel("🔍") 
        search_icon.setStyleSheet("color: #999; font-size: 16px; border: none;")
        search_layout.addWidget(search_icon)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Тауар атауы")
        self.search_input.textChanged.connect(self.filter_table)
        self.search_input.setFixedHeight(30)
        self.search_input.setStyleSheet("""
            QLineEdit {
                border: none; 
                font-size: 14px;
                color: black; 
                background-color: transparent;
            }
        """)
        search_layout.addWidget(self.search_input)
        main_layout.addWidget(search_container)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Тауар атауы", "Штрих-код", "Бағасы", "Басып шығару саны", 
            "Қоймадағы саны", "Артикул", "Әрекеттер"
        ])
        
        self.table.verticalHeader().setDefaultSectionSize(60)
        
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #E0E0E0;
                border-radius: 5px;
                color: black; 
                gridline-color: #F0F0F0;
                font-size: 14px;
            }
            QTableWidget::item {
                padding-left: 10px;
                border-bottom: 1px solid #F0F0F0;
                color: black; 
            }
            QTableWidget::item:selected {
                background-color: #E3F2FD; 
                color: black;
            }
        """)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        header.setStyleSheet("""
            QHeaderView::section {
                background-color: #F8F9FA;
                color: #333; 
                padding: 8px;
                border: none;
                border-bottom: 2px solid #E0E0E0;
                font-weight: bold;
                font-size: 13px;
            }
        """)
        
        self.table.verticalHeader().setVisible(False) 
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.DoubleClicked) 
        self.table.setShowGrid(False) 

        main_layout.addWidget(self.table)
        
    def load_data(self):
        self.table.setRowCount(0)

        try:
            rows = self.db.get_items_for_printing()
            
            self.table.setRowCount(len(rows))

            for row_idx, row_data in enumerate(rows):
                p_name = str(row_data[0])
                p_barcode = str(row_data[1]) if row_data[1] else ""
                p_price = float(row_data[2]) if row_data[2] else 0.0
                p_stock = int(row_data[3]) if row_data[3] else 0
                p_article = str(row_data[4]) if row_data[4] else ""

                self.table.setItem(row_idx, 0, QTableWidgetItem(p_name))
                
                self.table.setItem(row_idx, 1, QTableWidgetItem(p_barcode))
                
                price_item = QTableWidgetItem(f"{p_price:.2f}")
                price_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.table.setItem(row_idx, 2, price_item)
                
                spin_box = QSpinBox()
                spin_box.setRange(0, 1000)
                spin_box.setValue(1)
                spin_box.setAlignment(Qt.AlignCenter)
                
                spin_box.setStyleSheet("""
                    QSpinBox {
                        border: 1px solid #999; 
                        border-radius: 4px; 
                        padding: 2px;
                        background-color: white;
                        color: black;  
                        font-weight: bold;
                        font-size: 14px;
                    }
                    QSpinBox::up-button, QSpinBox::down-button {
                        width: 25px; 
                        background-color: #E0E0E0; 
                        border: 1px solid #AAA;
                        border-radius: 2px;
                        margin: 1px;
                    }
                    QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                        background-color: #D0D0D0; 
                    }
                    QSpinBox::up-arrow, QSpinBox::down-arrow {
                        width: 10px;
                        height: 10px;
                        color: black; 
                    }
                """)
                
                self.table.setCellWidget(row_idx, 3, spin_box)
                
                stock_item = QTableWidgetItem(str(p_stock))
                stock_item.setTextAlignment(Qt.AlignCenter)
                stock_item.setFlags(stock_item.flags() & ~Qt.ItemIsEditable) 
                self.table.setItem(row_idx, 4, stock_item)
                
                art_item = QTableWidgetItem(p_article)
                art_item.setFlags(art_item.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row_idx, 5, art_item)

                item_dict = {
                    'name': p_name,
                    'barcode': p_barcode,
                    'price': f"{p_price:.2f}",
                    'count_stock': p_stock,
                    'articul': p_article,
                    'manufacturer': "" 
                }
                self.add_action_buttons(row_idx, item_dict)

        except Exception as e:
            print(f"Деректерді жүктеу кезіндегі қате: {e}")

    def add_action_buttons(self, row_idx, item_dict):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(5, 2, 5, 2)
        layout.setSpacing(10)
        layout.setAlignment(Qt.AlignCenter)
        
        btn_preview = QPushButton()
        btn_preview.setIcon(QIcon("assets/edit_icon.png")) 
        btn_preview.setIconSize(QSize(20, 20))
        btn_preview.setFixedSize(35, 35)
        btn_preview.setCursor(Qt.PointingHandCursor)
        btn_preview.setStyleSheet("QPushButton { background-color: #007BFF; border: none; border-radius: 5px; } QPushButton:hover { background-color: #0056b3; }")
        
        btn_preview.clicked.connect(lambda: self.open_preview_dialog(item_dict, row_idx))
        layout.addWidget(btn_preview)
        
        btn_print = QPushButton()
        btn_print.setIcon(QIcon("assets/print_icon.png"))
        btn_print.setIconSize(QSize(20, 20))
        btn_print.setFixedSize(35, 35)
        btn_print.setCursor(Qt.PointingHandCursor)
        btn_print.setStyleSheet("QPushButton { background-color: #4CAF50; border: none; border-radius: 5px; } QPushButton:hover { background-color: #45a049; }")
        
        btn_print.clicked.connect(lambda: self.open_preview_dialog(item_dict, row_idx, print_immediately=True))
        layout.addWidget(btn_print)

        self.table.setCellWidget(row_idx, 6, widget)

    def open_preview_dialog(self, item_dict, row_idx, print_immediately=False):
        
        spin_widget = self.table.cellWidget(row_idx, 3)
        
        if isinstance(spin_widget, QSpinBox):
            count_val = spin_widget.value() 
        else:
            count_val = 1 
            
        item_dict['count'] = count_val 
        
        dialog = PriceTagPreviewDialog(item_dict, self)
        
        if print_immediately:
            dialog.start_system_print()
        else:
            dialog.exec()
            
    def filter_table(self):
        search_text = self.search_input.text().lower().strip()
        
        for row in range(self.table.rowCount()):
            item_name = self.table.item(row, 0)
            item_code = self.table.item(row, 1)
            
            name_text = item_name.text().lower() if item_name else ""
            code_text = item_code.text().lower() if item_code else ""
            
            if search_text in name_text or search_text in code_text:
                self.table.setRowHidden(row, False)
            else:
                self.table.setRowHidden(row, True)