import os
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QFrame, QListWidget, QListWidgetItem, 
                               QWidget, QSplitter)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QColor, QFont, QIcon

# === ГЛОБАЛЬНЫЙ СТИЛЬ (ЧЕРНЫЙ ТЕКСТ) ===
GLOBAL_STYLE = """
    QWidget {
        color: black;
        font-family: 'Segoe UI';
    }
    QDialog { background-color: #F5F6FA; }
    
    /* Карточки и панели */
    QFrame.card {
        background-color: white;
        border-radius: 8px;
        border: 1px solid #E5E7EB;
    }
    
    /* Поля ввода и поиска */
    QLineEdit {
        background-color: white;
        color: black;
        border: 1px solid #D1D5DB;
        border-radius: 6px;
        padding: 8px;
        font-size: 14px;
    }

    /* Список слева */
    QListWidget {
        background-color: white;
        border: 1px solid #E5E7EB;
        border-radius: 8px;
        outline: none;
    }
    QListWidget::item {
        border-bottom: 1px solid #F3F4F6;
        padding: 10px;
        color: black;
    }
    QListWidget::item:selected {
        background-color: #E0F2FE; /* Светло-голубой при выборе */
        color: black;
        border-left: 4px solid #3B82F6;
    }

    /* Таблица справа */
    QTableWidget {
        background-color: white;
        color: black;
        border: 1px solid #E5E7EB;
        border-radius: 8px;
        gridline-color: #F3F4F6;
    }
    QHeaderView::section {
        background-color: #F9FAFB;
        color: black;
        border: none;
        border-bottom: 2px solid #E5E7EB;
        padding: 10px;
        font-weight: bold;
    }
    QTableWidget::item {
        padding: 5px;
        color: black;
    }
    
    /* Метки статистики */
    QLabel.stat-label { color: #6B7280; font-size: 13px; }
    QLabel.stat-value { color: black; font-size: 20px; font-weight: bold; }
"""

class SuppliersWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Поставщики")
        self.resize(1400, 800)
        self.db = db
        self.setStyleSheet(GLOBAL_STYLE)
        
        # Основной слой
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)
        
        # 1. ЗАГОЛОВОК
        header_layout = QHBoxLayout()
        title = QLabel("Поставщики")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: black;")
        
        btn_close = QPushButton("✕")
        btn_close.setFixedSize(30, 30)
        btn_close.clicked.connect(self.close)
        btn_close.setStyleSheet("background: transparent; color: black; font-size: 18px; border: none;")
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(btn_close)
        main_layout.addLayout(header_layout)

        # 2. ВЕРХНИЕ КАРТОЧКИ (СТАТИСТИКА)
        self.setup_top_stats(main_layout)

        # 3. ОСНОВНАЯ РАБОЧАЯ ОБЛАСТЬ (Разделитель)
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(1)
        splitter.setStyleSheet("QSplitter::handle { background-color: #D1D5DB; }")

        # === ЛЕВАЯ ЧАСТЬ (Список поставщиков) ===
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 10, 0) # Отступ справа

        # Поиск
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Поиск поставщика...")
        self.search_input.textChanged.connect(self.filter_suppliers)
        left_layout.addWidget(self.search_input)

        # Список
        self.list_widget = QListWidget()
        self.list_widget.itemClicked.connect(self.on_supplier_clicked)
        left_layout.addWidget(self.list_widget)
        
        splitter.addWidget(left_widget)

        # === ПРАВАЯ ЧАСТЬ (Детали) ===
        right_widget = QWidget()
        right_widget.setStyleSheet("background-color: white; border-radius: 8px; border: 1px solid #E5E7EB;")
        self.right_layout = QVBoxLayout(right_widget)
        self.right_layout.setContentsMargins(20, 20, 20, 20)
        
        # Хедер правой части (Информация о выбранном)
        self.setup_right_header()
        
        # Таблица истории
        self.setup_table()

        splitter.addWidget(right_widget)
        
        # Настройка пропорций (30% слева, 70% справа)
        splitter.setSizes([400, 1000])
        
        main_layout.addWidget(splitter)

        # Загрузка данных
        self.load_data()

    def setup_top_stats(self, parent_layout):
        """Создает 3 верхние карточки"""
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(20)

        # Карточка 1: Всего поставщиков
        self.card_total_suppliers = self.create_stat_card("Всего поставщиков", "0", "👥", "#EFF6FF", "#3B82F6")
        stats_layout.addWidget(self.card_total_suppliers)

        # Карточка 2: Всего приходов
        self.card_total_docs = self.create_stat_card("Всего приходов", "0", "📦", "#ECFDF5", "#10B981")
        stats_layout.addWidget(self.card_total_docs)

        # Карточка 3: Общая сумма
        self.card_total_money = self.create_stat_card("Общая сумма закупок", "0.00 тнг", "💲", "#FFFBEB", "#F59E0B")
        stats_layout.addWidget(self.card_total_money)

        parent_layout.addLayout(stats_layout)

    def create_stat_card(self, title, value, icon, bg_color, icon_color):
        """Вспомогательная функция для рисования красивой карточки"""
        frame = QFrame()
        frame.setProperty("class", "card") # Для CSS
        frame.setStyleSheet(f".card {{ background-color: {bg_color}; border: none; }}")
        
        layout = QHBoxLayout(frame)
        
        # Иконка
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet(f"font-size: 24px; color: {icon_color}; background: transparent;")
        layout.addWidget(icon_lbl)
        
        # Текст
        text_layout = QVBoxLayout()
        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("color: #4B5563; font-size: 13px; background: transparent;")
        
        lbl_value = QLabel(value)
        lbl_value.setStyleSheet("color: black; font-size: 20px; font-weight: bold; background: transparent;")
        
        text_layout.addWidget(lbl_title)
        text_layout.addWidget(lbl_value)
        layout.addLayout(text_layout)
        layout.addStretch()
        
        return frame

    def setup_right_header(self):
        """Заголовок правой панели (инфо о выбранном поставщике)"""
        self.lbl_supplier_name = QLabel("Выберите поставщика")
        self.lbl_supplier_name.setStyleSheet("font-size: 22px; font-weight: bold; color: black;")
        
        # Статистика конкретного поставщика (в ряд)
        stats_row = QHBoxLayout()
        
        self.lbl_sup_docs = QLabel("Приходов: 0")
        self.lbl_sup_items = QLabel("Товаров: 0")
        self.lbl_sup_sum = QLabel("Общая сумма: 0 тнг")
        self.lbl_sup_date = QLabel("Последний приход: -")

        # Стиль для подзаголовков
        for lbl in [self.lbl_sup_docs, self.lbl_sup_items, self.lbl_sup_sum, self.lbl_sup_date]:
            lbl.setStyleSheet("color: #374151; font-size: 14px;")
            stats_row.addWidget(lbl)
            stats_row.addSpacing(20)
        
        stats_row.addStretch()
        
        self.right_layout.addWidget(self.lbl_supplier_name)
        self.right_layout.addSpacing(10)
        self.right_layout.addLayout(stats_row)
        self.right_layout.addSpacing(20)

    def setup_table(self):
        """Таблица товаров справа"""
        self.table = QTableWidget()
        columns = ["Дата", "Наименование товара", "Артикул", "Штрих код", "Кол-во", "Цена закупа", "Сумма"]
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.Stretch) # Имя товара
        
        self.right_layout.addWidget(self.table)

    def load_data(self):
        """Загружает список поставщиков из БД"""
        self.suppliers_data = self.db.get_all_suppliers_summary()
        self.populate_list(self.suppliers_data)
        
        # Обновляем верхние карточки
        total_suppliers = len(self.suppliers_data)
        total_docs = sum(x[1] for x in self.suppliers_data)
        total_money = sum(x[2] for x in self.suppliers_data)
        
        # Обновляем текст в карточках (находим QLabel внутри layout)
        # Это немного "хак", но работает быстрее, чем сохранять ссылки на каждый лейбл
        self.card_total_suppliers.findChildren(QLabel)[2].setText(str(total_suppliers))
        self.card_total_docs.findChildren(QLabel)[2].setText(str(total_docs))
        self.card_total_money.findChildren(QLabel)[2].setText(f"{total_money:,.2f} тнг".replace(",", " "))

    def populate_list(self, data):
        """Заполняет левый список виджетами"""
        self.list_widget.clear()
        
        for sup_data in data:
            # sup_data = (Name, Doc Count, Total Money, Last Date)
            name, count, money, date = sup_data
            
            item = QListWidgetItem(self.list_widget)
            item.setSizeHint(QSize(0, 70)) # Высота элемента
            
            # Создаем красивый виджет для элемента списка
            widget = QWidget()
            w_layout = QVBoxLayout(widget)
            w_layout.setContentsMargins(5, 5, 5, 5)
            w_layout.setSpacing(2)
            
            top_row = QHBoxLayout()
            lbl_name = QLabel(name)
            lbl_name.setStyleSheet("font-weight: bold; font-size: 15px; color: black;")
            
            lbl_count = QLabel(str(count))
            lbl_count.setStyleSheet("color: #6B7280; font-size: 12px;")
            
            top_row.addWidget(lbl_name)
            top_row.addStretch()
            top_row.addWidget(lbl_count)
            
            bot_row = QHBoxLayout()
            lbl_money = QLabel(f"{money:,.2f} тнг".replace(",", " "))
            lbl_money.setStyleSheet("color: #059669; font-weight: bold; font-size: 13px;") # Зеленый для денег
            
            lbl_date = QLabel(str(date))
            lbl_date.setStyleSheet("color: #9CA3AF; font-size: 11px;")
            
            bot_row.addWidget(lbl_money)
            bot_row.addStretch()
            bot_row.addWidget(lbl_date)
            
            w_layout.addLayout(top_row)
            w_layout.addLayout(bot_row)
            
            self.list_widget.setItemWidget(item, widget)
            # Храним имя поставщика в элементе
            item.setData(Qt.UserRole, name)

    def filter_suppliers(self, text):
        """Фильтр списка по имени"""
        text = text.lower()
        filtered = [s for s in self.suppliers_data if text in str(s[0]).lower()]
        self.populate_list(filtered)

    def on_supplier_clicked(self, item):
        """Клик по поставщику в списке"""
        supplier_name = item.data(Qt.UserRole)
        self.lbl_supplier_name.setText(supplier_name)
        
        # Загружаем историю товаров
        history = self.db.get_supplier_history(supplier_name)
        
        # Обновляем таблицу
        self.table.setRowCount(0)
        total_items_count = 0
        total_items_sum = 0
        
        for row, data in enumerate(history):
            # data = (date, name, article, barcode, qty, price, sum)
            self.table.insertRow(row)
            
            date, name, art, bar, qty, price, s_sum = data
            
            total_items_count += qty
            total_items_sum += s_sum
            
            self.table.setItem(row, 0, QTableWidgetItem(str(date)))
            self.table.setItem(row, 1, QTableWidgetItem(str(name)))
            self.table.setItem(row, 2, QTableWidgetItem(str(art) if art else "-"))
            self.table.setItem(row, 3, QTableWidgetItem(str(bar)))
            self.table.setItem(row, 4, QTableWidgetItem(f"{qty} шт"))
            self.table.setItem(row, 5, QTableWidgetItem(f"{price:,.2f}"))
            self.table.setItem(row, 6, QTableWidgetItem(f"{s_sum:,.2f}"))

        # Обновляем статистику в хедере справа
        # Ищем в suppliers_data инфу о количестве приходов
        sup_stat = next((s for s in self.suppliers_data if s[0] == supplier_name), None)
        doc_count = sup_stat[1] if sup_stat else 0
        last_date = sup_stat[3] if sup_stat else "-"
        
        self.lbl_sup_docs.setText(f"Приходов: {doc_count}")
        self.lbl_sup_items.setText(f"Товаров: {total_items_count:.2f} шт")
        
        # Зеленый цвет для денег в статистике
        self.lbl_sup_sum.setText(f"Общая сумма: {total_items_sum:,.2f} тнг".replace(",", " "))
        self.lbl_sup_sum.setStyleSheet("color: #059669; font-weight: bold; font-size: 14px;") 
        
        self.lbl_sup_date.setText(f"Последний приход: {last_date}")