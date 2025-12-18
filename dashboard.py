import sys
import os
from database import Database
from manufacturers_window import ManufacturersWindow
from price_tag_printing import PriceTagPrintingWindow
from writeoff_window import WriteOffWindow
from deleted_items_window import DeletedItemsWindow
from banned_goods_window import BannedGoodsWindow
from incoming_history_window import IncomingHistoryWindow
from invoice_check_window import InvoiceCheckWindow
from return_supplier_window import ReturnSupplierWindow
from supplier_returns_history_window import SupplierReturnsHistoryWindow
from cash_register_window import CashRegisterWindow
from warehouse1_state_window import WarehouseStateWindow
from suppliers_window import SuppliersWindow
from period_analysis_window import PeriodAnalysisWindow
from sum_period_window import SumPeriodWindow
from print_window import PrintSelectionWindow
from financial_doc_window import FinancialDocWindow
from currency_window import CurrencyRateWindow
from discount_window import DiscountPolicyWindow
from promotions_window import PromotionsWindow
from employee_window import AddEmployeeWindow
from locations_window import LocationsWindow
from incoming_window import IncomingWindow
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QPushButton, QToolButton, QFrame, QSizePolicy, QSpacerItem, 
                               QGraphicsDropShadowEffect, QMenu,
                               QDialog, QMessageBox)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QFont, QPixmap, QPainter, QBrush, QColor, QAction

COLORS = {
    "background": "#F5F6FA",
    "card_bg": "#FFFFFF",
    "text_dark": "#000000",
    "text_gray": "#7D7D7D",
    "accent": "#E8B055",
    "toolbar_bg": "#F2F3F5",
    "button_hover": "#E0E0E0",
    "icon_gold": "#E8B055",
    "text_menu": "#333333"
}
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

class OwnerDashboard(QMainWindow):
    def __init__(self, shop_name="Бас кеңсе", current_shop_id=0, shop_id=0):
        super().__init__()
        self.setWindowTitle(f"Басқару панелі - {shop_name}")
        self.resize(1400, 900)
        self.current_shop_id = shop_id 
        self.current_shop_name = shop_name
        self.setStyleSheet(f"background-color: {COLORS['background']};")
        self.db = Database()

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self.main_layout = QVBoxLayout(central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        self.setup_header()
        self.setup_menu_bar()
        self.setup_toolbar()
        self.setup_workspace()

    def setup_header(self):
        header = QFrame()
        header.setStyleSheet("background-color: transparent;")
        header.setFixedHeight(40)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(15, 0, 15, 0)

        title = QLabel("MarketFlow POS")
        title.setFont(QFont("Segoe UI", 10))
        title.setStyleSheet("color: #555;")
        layout.addWidget(title)

        layout.addStretch()

        close_btn = QPushButton("✕")
        close_btn.setFixedSize(30, 30)
        close_btn.clicked.connect(self.close)
        close_btn.setStyleSheet("""
            QPushButton { border: none; background: transparent; font-size: 16px; color: #555; }
            QPushButton:hover { color: red; }
        """)
        layout.addWidget(close_btn)

        self.main_layout.addWidget(header)

    def setup_menu_bar(self):
        menu_frame = QFrame()
        menu_frame.setFixedHeight(50)
        layout = QHBoxLayout(menu_frame)
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(5)

        menu_items = [
            ("Тауартану", "box.png"), 
            ("Құжат", "doc.png"),
            ("Төлем", "card.png"), 
            ("Маркетинг", "speaker.png"), 
            ("Баптау", "settings.png"),
            ("Көмек", "help.png")
        ]

        for text, icon_name in menu_items:
            btn = QToolButton()
            btn.setText(f" {text}")
            btn.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
            btn.setFont(QFont("Segoe UI", 10))
            
            btn.setStyleSheet(f"""
                QToolButton {{
                    border: none; 
                    background: transparent; 
                    color: {COLORS['text_menu']};
                    padding: 5px 10px;
                    border-radius: 5px;
                }}
                QToolButton:hover {{ background-color: {COLORS['button_hover']}; }}
                QToolButton::menu-indicator {{ image: none; }}
            """)

            if text == "Тауартану":
                btn.setPopupMode(QToolButton.InstantPopup)
                menu = QMenu(btn)
                actions = [
                    ("Биркаларды басу", self.open_price_tag_printing),
                    ("Өндіруші", self.open_manufacturers),
                    ("Жойылған тауар", self.open_deleted_items),
                    ("Тапсырысқа тыйым салынған тауар", self.open_banned_goods),
                ]
                for t, f in actions:
                    act = QAction(t, self); act.triggered.connect(f); menu.addAction(act)
                menu.setStyleSheet("""
                    QMenu { background-color: white; border: 1px solid #E5E7EB; border-radius: 6px; padding: 5px; }
                    QMenu::item { color: black; padding: 8px 25px; font-size: 13px; }
                    QMenu::item:selected { background-color: #F3F4F6; }
                """)
                btn.setMenu(menu)

            elif text == "Құжат":
                btn.setPopupMode(QToolButton.InstantPopup)
                menu = QMenu(btn)
                actions = [
                    ("Тауар кірісі", self.open_incoming_history),
                    ("Кіріс жүкқұжаттарын тексеру", self.open_invoice_check),
                    ("Жеткізушіге тауар қайтару", self.open_supplier_returns_history),
                    ("Қоймадан тауарды есептен шығару", self.open_writeoff_window)
                ]
                for t, f in actions:
                    act = QAction(t, self); act.triggered.connect(f); menu.addAction(act)
                menu.setStyleSheet("""
                    QMenu { background-color: white; border: 1px solid #E5E7EB; border-radius: 6px; padding: 5px; }
                    QMenu::item { color: black; padding: 8px 25px; font-size: 13px; }
                    QMenu::item:selected { background-color: #F3F4F6; }
                """)
                btn.setMenu(menu)

            elif text == "Төлем":
                btn.setPopupMode(QToolButton.InstantPopup)
                menu = QMenu(btn)
                actions = [
                    ("Қаржылық құжат", "finance.png", self.open_financial_doc),
                    ("Валюта бағамы", "coin.png", self.open_currency_rate),
                    ("Валюта айырбастау", "exchange.png", self.open_currency_exchange)
                ]
                for t, icon, f in actions:
                    act = QAction(t, self)
                    icon_path = os.path.join(ASSETS_DIR, icon)
                    if os.path.exists(icon_path): act.setIcon(QIcon(icon_path))
                    if f: act.triggered.connect(f)
                    menu.addAction(act)
                menu.setStyleSheet("""
                    QMenu { background-color: white; border: 1px solid #E5E7EB; border-radius: 6px; padding: 5px; }
                    QMenu::item { color: black; padding: 8px 25px; font-size: 13px; }
                    QMenu::item:selected { background-color: #F3F4F6; }
                    QMenu::icon { padding-left: 10px; }
                """)
                btn.setMenu(menu)

            elif text == "Маркетинг":
                btn.setPopupMode(QToolButton.InstantPopup)
                menu = QMenu(btn)
                
                actions = [
                    ("Жеңілдіктер саясаты", "discount.png", self.open_discount_policy),
                    ("Акциялар", "gift.png", self.open_promotions)
                ]
                
                for t, icon, f in actions:
                    act = QAction(t, self)
                    icon_path = os.path.join(ASSETS_DIR, icon)
                    if os.path.exists(icon_path): act.setIcon(QIcon(icon_path))
                    
                    if f: act.triggered.connect(f)
                    menu.addAction(act)

                menu.setStyleSheet("""
                    QMenu { background-color: white; border: 1px solid #E5E7EB; border-radius: 6px; padding: 5px; }
                    QMenu::item { color: black; padding: 8px 25px; font-size: 13px; }
                    QMenu::item:selected { background-color: #F3F4F6; }
                    QMenu::icon { padding-left: 10px; }
                """)
                btn.setMenu(menu)
                
            elif text == "Баптау":
                btn.setPopupMode(QToolButton.InstantPopup)
                menu = QMenu(btn)
                actions = [
                    ("Қоймалар мен Дүкендер", "store.png", self.open_locations_window),
                    ("Қызметкерлер", "users.png", self.open_employee_window),
                    ("Сақтық көшірме жасау", "backup.png", self.open_settings)
                ]
                for t, icon, f in actions:
                    act = QAction(t, self)
                    if f: act.triggered.connect(f)
                    menu.addAction(act)
                menu.setStyleSheet("""
                    QMenu { background-color: white; border: 1px solid #E5E7EB; border-radius: 6px; padding: 5px; }
                    QMenu::item { color: black; padding: 8px 25px; font-size: 13px; }
                    QMenu::item:selected { background-color: #F3F4F6; }
                """)
                btn.setMenu(menu)

            layout.addWidget(btn)

        layout.addStretch()
        self.main_layout.addWidget(menu_frame)

    def setup_toolbar(self):
        toolbar = QFrame()
        toolbar.setFixedHeight(70) 
        toolbar.setStyleSheet(f"background-color: {COLORS['toolbar_bg']};")
        
        layout = QHBoxLayout(toolbar)
        layout.setContentsMargins(15, 5, 15, 5)
        layout.setSpacing(8)

        actions_group1 = [
            ("incoming.png", "Тауар кірісі"),
            ("cash_register.png", "Касса"),
            ("return_supplier.png", "Жеткізушіге қайтару"),
        ]
        
        actions_group2 = [
            ("warehouse_status.png", "Қойма жағдайы"),
            ("writeoff.png", "Қоймадан есептен шығару"),
            ("suppliers.png", "Жеткізушілер"),
        ]

        actions_group3 = [
            ("period.png", "Кезең"),
            ("sum_period.png", "Кезеңдегі тауар сомасы"),
            ("print.png", "Басу"),
        ]

        actions_group4 = [
            ("settings.png", "Баптаулар"),
            ("help.png", "Көмек"),
            ("users.png", "Қызметкерлер"),
        ]

        self.create_button_group(layout, actions_group1)
        self.add_separator(layout)
        self.create_button_group(layout, actions_group2)
        self.add_separator(layout)
        self.create_button_group(layout, actions_group3)
        self.add_separator(layout)
        self.create_button_group(layout, actions_group4)

        layout.addStretch()
        self.main_layout.addWidget(toolbar)
        
    def open_price_tag_printing(self):
        self.current_content = PriceTagPrintingWindow(self.db, self)
        
        if self.main_content_layout.count() > 0:
            item = self.main_content_layout.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()

        self.main_content_layout.addWidget(self.current_content)

    def create_button_group(self, layout, buttons_list):
        for icon_name, tooltip_text in buttons_list:
            btn = QPushButton()
            btn.setFixedSize(45, 45)
            btn.setToolTip(tooltip_text)
            
            shadow = QGraphicsDropShadowEffect(btn)
            shadow.setBlurRadius(15)
            shadow.setXOffset(0)
            shadow.setYOffset(3)
            shadow.setColor(QColor(0, 0, 0, 40)) 
            btn.setGraphicsEffect(shadow)

            full_icon_path = os.path.join(ASSETS_DIR, icon_name)
            if os.path.exists(full_icon_path):
                btn.setIcon(QIcon(full_icon_path))
                btn.setIconSize(QSize(28, 28))
            else:
                btn.setText(tooltip_text[:2]) 
            
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: #FFFFFF;
                    border: none;
                    border-radius: 8px;
                    font-weight: bold;
                    color: #555;
                    margin: 2px; 
                }}
                QPushButton:hover {{
                    background-color: {COLORS['button_hover']};
                }}
                QPushButton:pressed {{
                    background-color: #E0E0E0;
                    margin-top: 4px;
                    margin-bottom: 0px;
                }}
                QToolTip {{
                    background-color: #333;
                    color: white;
                    border: none;
                    padding: 5px;
                }}
            """)
            
            if tooltip_text == "Тауар кірісі":
                btn.clicked.connect(self.open_incoming_window) 
            
            elif tooltip_text == "Қоймадан есептен шығару":
                 btn.clicked.connect(self.open_writeoff_window)

            elif tooltip_text == "Жеткізушіге қайтару":
                 btn.clicked.connect(self.open_return_supplier)

            elif tooltip_text == "Касса":
                btn.clicked.connect(self.open_cash_register) 
                
            elif tooltip_text == "Қойма жағдайы":
                btn.clicked.connect(self.open_warehouse_state)
            
            elif tooltip_text == "Жеткізушілер":
                btn.clicked.connect(self.open_suppliers_window)
                
            elif tooltip_text == "Кезең":
                btn.clicked.connect(self.open_period_analysis)
                
            elif tooltip_text == "Кезеңдегі тауар сомасы":
                btn.clicked.connect(self.open_sum_period_window)
                
            elif tooltip_text == "Басу":
                btn.clicked.connect(self.open_print_window)
            
            elif tooltip_text == "Қызметкерлер":
                btn.clicked.connect(self.open_employee_window)
                
            else:
                btn.clicked.connect(lambda checked, t=tooltip_text: print(f"Батырма басылды: {t}"))
            
            layout.addWidget(btn)
    def add_separator(self, layout):
        line = QFrame()
        line.setFrameShape(QFrame.VLine)
        line.setFrameShadow(QFrame.Sunken)
        line.setStyleSheet("border: none; background-color: #D1D1D1;")
        line.setFixedWidth(1)
        line.setFixedHeight(30)
        layout.addWidget(line)


    def setup_workspace(self):
        self.main_content_layout = QVBoxLayout()
        self.main_content_layout.setContentsMargins(20, 40, 20, 20)
        self.main_layout.addLayout(self.main_content_layout)

        self.welcome_card = QFrame()
        self.welcome_card.setStyleSheet("""
            background-color: transparent;
            border: none;
        """)

        self.welcome_card.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        
        self.main_content_layout.addWidget(self.welcome_card)

        card_layout = QVBoxLayout(self.welcome_card)
        card_layout.setAlignment(Qt.AlignCenter)
        card_layout.setSpacing(20)

        logo_label = QLabel()
        logo_path_png = os.path.join(ASSETS_DIR, "logo.png")
        logo_path_jpg = os.path.join(ASSETS_DIR, "logo.jpg")
        
        final_logo_path = None
        if os.path.exists(logo_path_png):
            final_logo_path = logo_path_png
        elif os.path.exists(logo_path_jpg):
            final_logo_path = logo_path_jpg
        
        if final_logo_path:
            pixmap = QPixmap(final_logo_path)
            pixmap = pixmap.scaledToWidth(500, Qt.SmoothTransformation)
            logo_label.setPixmap(pixmap)
        else:
            logo_label.setText("MarketFlow POS")
            logo_label.setFont(QFont("Arial Black", 40, QFont.Bold))
            logo_label.setStyleSheet(f"color: {COLORS['icon_gold']};")

        card_layout.addWidget(logo_label, alignment=Qt.AlignCenter)



        
    def open_incoming_window(self):
        self.incoming_window = IncomingWindow(self.db, self.current_shop_id)
        self.incoming_window.show()
        
    def open_manufacturers(self):
        window = ManufacturersWindow(self.db, self)
        window.exec()
        
    def open_writeoff_window(self):
        window = WriteOffWindow(self.db, self)
        window.exec()
        
    def open_deleted_items(self):
        window = DeletedItemsWindow(self.db, self)
        window.exec()
        
    def open_banned_goods(self):
        window = BannedGoodsWindow(self.db, self)
        window.exec()
        

    def open_incoming_history(self):
        from incoming_window import IncomingWindow
        window = IncomingWindow(self.db, self.current_shop_id) 
        window.show()
        self._incoming_win = window
        
    def open_invoice_check(self):
        window = InvoiceCheckWindow(self.db, self)
        window.exec()
        
    def open_return_supplier(self):
        window = ReturnSupplierWindow(self.db, self)
        window.exec()
        
    def open_supplier_returns_history(self):
        window = SupplierReturnsHistoryWindow(self.db, self)
        window.exec()
        
    def open_cash_register(self):
        from cash_desk_selection import SelectCashDeskDialog
        desk_dialog = SelectCashDeskDialog(self.db, self)
        
        if desk_dialog.exec() == QDialog.Accepted:
            shop_name = desk_dialog.selected_desk_name
            shop_id = desk_dialog.selected_desk_id
            
            from cash_register_window import CashRegisterWindow
            self.cash_window = CashRegisterWindow(self.db, shop_name, shop_id, self)
            self.cash_window.show() 
        
    def open_warehouse_state(self):
        window = WarehouseStateWindow(self.db, self)
        window.exec()
        
    def open_suppliers_window(self):
        window = SuppliersWindow(self.db, self)
        window.exec()
        
    def open_period_analysis(self):
        window = PeriodAnalysisWindow(self.db, self)
        window.exec()
        
    def open_sum_period_window(self):
        window = SumPeriodWindow(self.db, self)
        window.exec()
        
    def open_print_window(self):
        window = PrintSelectionWindow(self.db, self)
        window.exec()
        
    def open_financial_doc(self):
        window = FinancialDocWindow(self.db, self)
        window.exec()
        
    def open_currency_rate(self):
        window = CurrencyRateWindow(self.db, self)
        window.exec()
        
    def open_currency_exchange(self):
        print("Валюта айырбастауды ашу")

    def open_discount_policy(self):
        window = DiscountPolicyWindow(self.db, self)
        window.exec()
        
    def open_promotions(self):
        window = PromotionsWindow(self.db, self)
        window.exec()
        
    def open_employee_window(self):
        window = AddEmployeeWindow(self.db, self)
        window.exec()
        
    def open_locations_window(self):
        window = LocationsWindow(self.db, self)
        window.exec()
        
    def open_settings(self):
        from settings_window import SettingsWindow
        dialog = SettingsWindow(self.db, self)
        dialog.exec()