import os
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QDateEdit, QTextEdit, 
                               QMessageBox, QFrame, QListWidget, QListWidgetItem,
                               QWidget, QGroupBox, QSpinBox, QCheckBox)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont

class PromotionsWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Акциялар")
        self.resize(1000, 700)
        self.db = db

        self.setStyleSheet("""
            QDialog { background-color: #F5F6FA; }
            
            QLabel { color: black; font-family: 'Segoe UI'; font-size: 14px; }
            QGroupBox { 
                color: black; font-weight: bold; border: 1px solid #D1D5DB; 
                border-radius: 6px; margin-top: 20px; font-size: 14px;
            }
            QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top left; padding: 0 5px; }

            QLineEdit, QDateEdit, QTextEdit, QSpinBox {
                background-color: white;
                border: 1px solid #D1D5DB;
                border-radius: 4px;
                padding: 8px;
                color: black;
                font-size: 13px;
            }
            QLineEdit:focus { border: 1px solid #C62828; }

            QListWidget#promo_list {
                background-color: white;
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                padding: 10px;
                color: black;
            }
            
            QListWidget#prod_list {
                background-color: white;
                border: 1px solid #D1D5DB;
                border-radius: 4px;
                color: black;
            }
            QListWidget#prod_list::item {
                border-bottom: 1px solid #eee;
                padding: 5px;
            }
            QListWidget#prod_list::item:hover { background-color: #f9f9f9; }

            QPushButton.btn-red {
                background-color: #C62828; 
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton.btn-red:hover { background-color: #B71C1C; }

            QPushButton.btn-close {
                background-color: white;
                border: 1px solid #ccc;
                color: black;
                border-radius: 6px;
                padding: 8px 20px;
            }
            QPushButton.btn-close:hover { background-color: #eee; }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        header = QFrame()
        header.setStyleSheet("background-color: #C62828;")
        header.setFixedHeight(50)
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(20, 0, 20, 0)
        
        lbl_title = QLabel("🎁 Акциялар")
        lbl_title.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        
        btn_x = QPushButton("✕")
        btn_x.setFixedSize(30, 30)
        btn_x.clicked.connect(self.close)
        btn_x.setStyleSheet("border: none; color: white; font-size: 18px; background: transparent;")
        
        h_layout.addWidget(lbl_title)
        h_layout.addStretch()
        h_layout.addWidget(btn_x)
        main_layout.addWidget(header)

        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(20)

        left_panel = QGroupBox("Жаңа акция")
        form_layout = QVBoxLayout(left_panel)
        form_layout.setSpacing(10)
        form_layout.setContentsMargins(15, 25, 15, 15)

        form_layout.addWidget(QLabel("Акция атауы *"))
        self.inp_name = QLineEdit()
        self.inp_name.setPlaceholderText("Мысалы: Көктемгі жеңілдіктер")
        form_layout.addWidget(self.inp_name)

        date_layout = QHBoxLayout()
        v1 = QVBoxLayout(); v1.addWidget(QLabel("Басталу күні *")); 
        self.date_start = QDateEdit(QDate.currentDate()); self.date_start.setCalendarPopup(True)
        v1.addWidget(self.date_start)
        
        v2 = QVBoxLayout(); v2.addWidget(QLabel("Аяқталу күні *")); 
        self.date_end = QDateEdit(QDate.currentDate().addDays(7)); self.date_end.setCalendarPopup(True)
        v2.addWidget(self.date_end)
        
        date_layout.addLayout(v1); date_layout.addLayout(v2)
        form_layout.addLayout(date_layout)

        form_layout.addWidget(QLabel("Жеңілдік (%) *"))
        self.inp_percent = QSpinBox()
        self.inp_percent.setRange(1, 100)
        self.inp_percent.setValue(10)
        form_layout.addWidget(self.inp_percent)

        form_layout.addWidget(QLabel("Акциядағы тауарлар (таңдаңыз):"))
        self.prod_list = QListWidget()
        self.prod_list.setObjectName("prod_list")
        self.prod_list.setFixedHeight(150)
        form_layout.addWidget(self.prod_list)

        form_layout.addWidget(QLabel("Сипаттама"))
        self.txt_desc = QTextEdit()
        self.txt_desc.setPlaceholderText("Акция шарттары...")
        self.txt_desc.setFixedHeight(60)
        form_layout.addWidget(self.txt_desc)

        self.btn_add = QPushButton("💾 Қосу")
        self.btn_add.setProperty("class", "btn-red")
        self.btn_add.setCursor(Qt.PointingHandCursor)
        self.btn_add.clicked.connect(self.add_promotion)
        form_layout.addWidget(self.btn_add)

        right_panel = QGroupBox("Акциялар тізімі")
        list_layout = QVBoxLayout(right_panel)
        list_layout.setContentsMargins(15, 25, 15, 15)

        self.list_promos = QListWidget()
        self.list_promos.setObjectName("promo_list")
        list_layout.addWidget(self.list_promos)
        
        btn_del = QPushButton("Акцияны жою")
        btn_del.setStyleSheet("color: #C62828; border: 1px solid #C62828; background: white; padding: 8px; border-radius: 4px;")
        btn_del.setCursor(Qt.PointingHandCursor)
        btn_del.clicked.connect(self.delete_promotion)
        list_layout.addWidget(btn_del)

        content_layout.addWidget(left_panel, 45)
        content_layout.addWidget(right_panel, 55)
        main_layout.addWidget(content_widget)

        footer = QHBoxLayout()
        footer.setContentsMargins(20, 10, 20, 20)
        footer.addStretch()
        btn_close = QPushButton("Жабу")
        btn_close.setProperty("class", "btn-close")
        btn_close.clicked.connect(self.close)
        footer.addWidget(btn_close)
        main_layout.addLayout(footer)

        self.load_inventory_items()
        self.load_promotions()

    def load_inventory_items(self):
        self.prod_list.clear()
        items = self.db.get_all_inventory()
        
        for item in items:
            p_id = item[0]
            name = item[1]
            
            list_item = QListWidgetItem(name)
            list_item.setFlags(list_item.flags() | Qt.ItemIsUserCheckable)
            list_item.setCheckState(Qt.Unchecked)
            list_item.setData(Qt.UserRole, p_id) 
            
            self.prod_list.addItem(list_item)

    def add_promotion(self):
        name = self.inp_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Қате", "Акция атауын енгізіңіз!")
            return

        start_date = self.date_start.date().toString("yyyy-MM-dd")
        end_date = self.date_end.date().toString("yyyy-MM-dd")
        percent = self.inp_percent.value()
        desc = self.txt_desc.toPlainText()

        selected_ids = []
        for i in range(self.prod_list.count()):
            item = self.prod_list.item(i)
            if item.checkState() == Qt.Checked:
                selected_ids.append(item.data(Qt.UserRole))
        
        if not selected_ids:
            QMessageBox.warning(self, "Назар аударыңыз", "Акцияға кем дегенде бір тауарды таңдаңыз!")
            return

        if self.db.add_promotion(name, start_date, end_date, percent, desc, selected_ids):
            QMessageBox.information(self, "Сәтті", "Акция қосылды!")
            self.inp_name.clear()
            self.txt_desc.clear()
            
            for i in range(self.prod_list.count()):
                self.prod_list.item(i).setCheckState(Qt.Unchecked)
            self.load_promotions()
        else:
            QMessageBox.critical(self, "Қате", "Акцияны сақтау мүмкін болмады.")

    def load_promotions(self):
        self.list_promos.clear()
        promos = self.db.get_active_promotions()

        if not promos:
            self.list_promos.addItem("Құрылған акциялар жоқ")
            return

        for p in promos:
            p_id = p[0]
            name = p[1]
            s_date = str(p[2])
            e_date = str(p[3])
            perc = p[4]
            prod_ids = p[5] 
            
            text = f"{name} (-{perc}%)\n"
            text += f"Кезең: {s_date} — {e_date}\n"
            text += f"Тауарлар: {len(prod_ids)} дана"
            
            item = QListWidgetItem(text)
            item.setData(Qt.UserRole, p_id)
            self.list_promos.addItem(item)

    def delete_promotion(self):
        curr_item = self.list_promos.currentItem()
        if not curr_item or not curr_item.data(Qt.UserRole):
            return
        
        p_id = curr_item.data(Qt.UserRole)
        if QMessageBox.question(self, "Жою", "Бұл акцияны жою керек пе?") == QMessageBox.Yes:
            if self.db.delete_promotion(p_id):
                self.load_promotions()