import os
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QListWidget, QListWidgetItem, 
                               QInputDialog, QMessageBox, QFrame, QTabWidget, QWidget, QLineEdit)
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QFont

class LocationsWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Дүкендер мен қоймаларды басқару")
        self.resize(600, 500)
        self.db = db

        self.setStyleSheet("""
            QDialog { background-color: #F5F6FA; }
            QLabel { color: black; font-family: 'Segoe UI'; font-size: 14px; }
            
            QListWidget {
                background-color: white;
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                color: black; 
                font-size: 14px;
                padding: 5px;
            }
            QListWidget::item { padding: 8px; border-bottom: 1px solid #eee; color: black; }
            QListWidget::item:selected { background-color: #E3F2FD; color: black; }
            
            QPushButton {
                background-color: white; border: 1px solid #D1D5DB; border-radius: 6px;
                color: black; padding: 8px 15px; font-weight: bold;
            }
            QPushButton:hover { background-color: #F3F4F6; }
            
            QPushButton#btn_add { background-color: #10B981; color: white; border: none; }
            QPushButton#btn_add:hover { background-color: #059669; }
            
            QPushButton#btn_del { background-color: #EF4444; color: white; border: none; }
            QPushButton#btn_del:hover { background-color: #DC2626; }

            QInputDialog { background-color: white; color: black; }
            QMessageBox { background-color: white; color: black; }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)

        lbl_title = QLabel("🏠 Қоймалар мен Сауда нүктелері")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 10px; color: black;")
        layout.addWidget(lbl_title)

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #D1D5DB; background: white; border-radius: 6px; }
            QTabBar::tab { background: #E5E7EB; color: black; padding: 10px 20px; border-top-left-radius: 6px; border-top-right-radius: 6px; margin-right: 2px; }
            QTabBar::tab:selected { background: white; font-weight: bold; border-bottom: 2px solid #2563EB; color: black; }
        """)
        
        self.tab_shops = QWidget()
        self.layout_shops = QVBoxLayout(self.tab_shops)
        self.list_shops = QListWidget()
        self.layout_shops.addWidget(self.list_shops)
        self.tabs.addTab(self.tab_shops, "🛒 Дүкендер")

        self.tab_warehouses = QWidget()
        self.layout_warehouses = QVBoxLayout(self.tab_warehouses)
        self.list_warehouses = QListWidget()
        self.layout_warehouses.addWidget(self.list_warehouses)
        self.tabs.addTab(self.tab_warehouses, "📦 Қоймалар")

        layout.addWidget(self.tabs)

        btn_layout = QHBoxLayout()
        
        self.btn_add = QPushButton("+ Қосу")
        self.btn_add.setObjectName("btn_add")
        self.btn_add.clicked.connect(self.add_location)
        
        self.btn_rename = QPushButton("✎ Атын өзгерту")
        self.btn_rename.clicked.connect(self.rename_location)
        
        self.btn_del = QPushButton("🗑 Жою")
        self.btn_del.setObjectName("btn_del")
        self.btn_del.clicked.connect(self.delete_location)

        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_rename)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_del)
        
        layout.addLayout(btn_layout)

        self.load_data()

    def load_data(self):
        self.list_shops.clear()
        self.list_warehouses.clear()
        
        try:
            cursor = self.db.conn.cursor()
            cursor.execute("SELECT id, name, type FROM locations ORDER BY id")
            locations = cursor.fetchall()
            
            for loc_id, name, loc_type in locations:
                item = QListWidgetItem(name)
                item.setData(Qt.UserRole, loc_id)
                item.setForeground(Qt.black) 
                
                if loc_type == 'shop':
                    self.list_shops.addItem(item)
                else:
                    self.list_warehouses.addItem(item)
        except Exception as e:
            print(f"Жүктеу қатесі: {e}")

    def get_input_text(self, title, label, default_text=""):
        dialog = QInputDialog(self)
        dialog.setWindowTitle(title)
        dialog.setLabelText(label)
        dialog.setTextValue(default_text)
        
        dialog.setStyleSheet("""
            QDialog { background-color: white; }
            QLabel { color: black; font-size: 14px; font-weight: bold; }
            QLineEdit { 
                color: black; 
                background-color: #FAFAFA; 
                border: 1px solid #ccc; 
                padding: 5px;
                font-size: 14px;
            }
            QPushButton {
                color: black;
                background-color: #f0f0f0;
                border: 1px solid #999;
                padding: 5px 15px;
            }
        """)
        
        ok = dialog.exec()
        text = dialog.textValue()
        return text, ok == 1

    def add_location(self):
        is_shop = (self.tabs.currentIndex() == 0)
        type_str = 'shop' if is_shop else 'warehouse'
        title = "Жаңа дүкен" if is_shop else "Жаңа қойма"
        
        name, ok = self.get_input_text("Қосу", f"Атауын енгізіңіз ({title}):")
        
        if ok and name:
            try:
                cursor = self.db.conn.cursor()
                cursor.execute("INSERT INTO locations (name, type) VALUES (%s, %s)", (name, type_str))
                self.db.conn.commit()
                self.load_data()
            except Exception as e:
                QMessageBox.critical(self, "Қате", str(e))

    def rename_location(self):
        current_list = self.list_shops if self.tabs.currentIndex() == 0 else self.list_warehouses
        item = current_list.currentItem()
        
        if not item:
            QMessageBox.warning(self, "Назар аударыңыз", "Атын өзгерту үшін нүктені таңдаңыз!")
            return
            
        old_name = item.text()
        loc_id = item.data(Qt.UserRole)
        
        new_name, ok = self.get_input_text("Атын өзгерту", "Жаңа атау:", default_text=old_name)
        
        if ok and new_name:
            try:
                cursor = self.db.conn.cursor()
                cursor.execute("UPDATE locations SET name = %s WHERE id = %s", (new_name, loc_id))
                self.db.conn.commit()
                self.load_data()
            except Exception as e:
                QMessageBox.critical(self, "Қате", str(e))

    def delete_location(self):
        current_list = self.list_shops if self.tabs.currentIndex() == 0 else self.list_warehouses
        item = current_list.currentItem()
        
        if not item: return
        
        loc_id = item.data(Qt.UserRole)
        name = item.text()
        
        msg = QMessageBox(self)
        msg.setWindowTitle("Жою")
        msg.setText(f"'{name}' жойылсын ба?")
        msg.setInformativeText("Операциялар тарихы осы ID-ге байланысты қалуы мүмкін.")
        msg.setIcon(QMessageBox.Question)
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        
        msg.setStyleSheet("""
            QMessageBox { background-color: white; }
            QLabel { color: black; font-size: 13px; }
            QPushButton { color: white; background-color: #EF4444; border: none; padding: 5px 15px; border-radius: 4px; }
            QPushButton:hover { background-color: #DC2626; }
        """)
        
        if msg.exec() == QMessageBox.Yes:
            try:
                cursor = self.db.conn.cursor()
                cursor.execute("DELETE FROM locations WHERE id = %s", (loc_id,))
                self.db.conn.commit()
                self.load_data()
            except Exception as e:
                QMessageBox.critical(self, "Қате", "Егер бұл нүкте бойынша операциялар болған болса, оны жою мүмкін емес!")