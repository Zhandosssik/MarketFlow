import psycopg2
from psycopg2 import sql
import time
from datetime import datetime
import subprocess
import os

DB_CONFIG = {
    "dbname": "zhandos",    
    "user": "postgres",      
    "password": "1212", 
    "host": "localhost",
    "port": "5432"
}

class Database:
    def __init__(self):
        self.conn = None
        self.db_params = {
            'dbname': 'zhandos', # Дерекқорыңның нақты аты
            'user': 'postgres',        # PostgreSQL логині
            'password': '1212', # Нақты пароліңізді жазыңыз
            'host': 'localhost',
            'port': '5432'
        }
        try:
            self.conn = psycopg2.connect(**DB_CONFIG)
            self.conn.autocommit = True
            
            self.create_all_tables()
            print("ДҚ-ға сәтті қосылды!")
        except Exception as e:
            print(f"ҚОСЫЛУ ҚАТЕСІ: {repr(e)}")
            
    def connect_db(self):
        try:
            # ТҮЗЕТІЛДІ: Енді параметрлерді db_params-тан алады
            return psycopg2.connect(**self.db_params)
        except Exception as e:
            print(f"Дерекқорға қосылу қатесі: {e}")
            return None

    def create_all_tables(self):
        with self.conn.cursor() as cursor:
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS business_info (
                    id SERIAL PRIMARY KEY,
                    business_name VARCHAR(255),
                    niche VARCHAR(100),
                    email VARCHAR(100),
                    outlets_count INTEGER,
                    warehouses_count INTEGER,
                    setup_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS locations (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100),
                    type VARCHAR(50) 
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS employees (
                    id SERIAL PRIMARY KEY,
                    first_name VARCHAR(100),
                    last_name VARCHAR(100),
                    position VARCHAR(100),
                    username VARCHAR(50) UNIQUE,
                    password VARCHAR(100),
                    is_active BOOLEAN DEFAULT TRUE
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS inventory (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255),
                    article VARCHAR(100),
                    barcode VARCHAR(100),
                    qty DECIMAL(10, 2) DEFAULT 0,
                    price_in DECIMAL(10, 2),
                    price_out DECIMAL(10, 2),
                    location_id INTEGER REFERENCES locations(id),
                    UNIQUE(barcode, location_id)
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS incoming_docs (
                    id SERIAL PRIMARY KEY,
                    supplier_name VARCHAR(255),
                    doc_date DATE DEFAULT CURRENT_DATE,
                    doc_number VARCHAR(50),
                    total_amount DECIMAL(15, 2) DEFAULT 0,
                    location_id INTEGER REFERENCES locations(id),
                    note TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS incoming_items (
                    id SERIAL PRIMARY KEY,
                    doc_id INTEGER REFERENCES incoming_docs(id) ON DELETE CASCADE,
                    product_id INTEGER REFERENCES inventory(id),
                    name VARCHAR(255),
                    article VARCHAR(100), 
                    barcode VARCHAR(50),
                    quantity DECIMAL(10, 2),
                    price_in DECIMAL(10, 2),
                    sum_total DECIMAL(15, 2)
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sales (
                    id SERIAL PRIMARY KEY,
                    doc_number VARCHAR(50),
                    date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    total_sum DECIMAL(15, 2),
                    payment_type VARCHAR(50),
                    cashier_name VARCHAR(100),
                    location_id INTEGER REFERENCES locations(id)
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sale_items (
                    id SERIAL PRIMARY KEY,
                    sale_id INTEGER REFERENCES sales(id) ON DELETE CASCADE,
                    product_name VARCHAR(255), 
                    barcode VARCHAR(100),      
                    qty DECIMAL(10, 2),        
                    price DECIMAL(10, 2),
                    total DECIMAL(10, 2)
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id SERIAL PRIMARY KEY,
                    category VARCHAR(100),
                    amount DECIMAL(15, 2),
                    location_id INTEGER REFERENCES locations(id),
                    date_added DATE DEFAULT CURRENT_DATE,
                    comment TEXT,
                    product_id INTEGER REFERENCES inventory(id),
                    qty DECIMAL(10, 2)
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS banned_goods (
                    id SERIAL PRIMARY KEY,
                    product_id INTEGER REFERENCES inventory(id),
                    reason TEXT,
                    date_added DATE DEFAULT CURRENT_DATE
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS supplier_returns (
                    id SERIAL PRIMARY KEY,
                    item_id INTEGER REFERENCES inventory(id),
                    quantity DECIMAL(10, 2),
                    reason VARCHAR(255),
                    date_created DATE DEFAULT CURRENT_DATE
                );
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS manufacturers (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255) UNIQUE NOT NULL,
                    country VARCHAR(255),
                    description TEXT
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS currency_rates (
                    code VARCHAR(5) PRIMARY KEY,
                    name VARCHAR(50),
                    rate DECIMAL(10, 2),
                    diff DECIMAL(10, 2),
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS discounts (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(200),
                    type VARCHAR(20),
                    value DECIMAL(10, 2),   
                    min_sum DECIMAL(15, 2), 
                    description TEXT,
                    is_active BOOLEAN DEFAULT TRUE
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS promotions (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(200),
                    start_date DATE,
                    end_date DATE,
                    discount_percent INTEGER,
                    description TEXT,
                    is_active BOOLEAN DEFAULT TRUE
                );
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS promotion_products (
                    id SERIAL PRIMARY KEY,
                    promotion_id INTEGER REFERENCES promotions(id) ON DELETE CASCADE,
                    product_id INTEGER
                );
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS financial_docs (
                    id SERIAL PRIMARY KEY,
                    doc_type VARCHAR(20),   
                    category VARCHAR(100),
                    amount DECIMAL(15, 2),
                    description TEXT,
                    date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            
            self._init_currencies(cursor)

    def _init_currencies(self, cursor):
        cursor.execute("SELECT COUNT(*) FROM currency_rates")
        if cursor.fetchone()[0] == 0:
            initial_data = [
                ('USD', 'АҚШ Доллары', 475.50, 2.30),
                ('EUR', 'Евро', 515.30, -3.10),
                ('RUB', 'Ресей рублі', 5.15, -0.03),
                ('CNY', 'Қытай юаны', 65.80, 0.30)
            ]
            cursor.executemany(
                "INSERT INTO currency_rates (code, name, rate, diff) VALUES (%s, %s, %s, %s)",
                initial_data
            )

    def is_setup_completed(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM business_info")
            count = cursor.fetchone()[0]
            return count > 0
        except Exception as e:
            print(f"Баптауларды тексеру қатесі: {e}")
            return False


    def save_business_info(self, name, niche, email, outlets, warehouses, admin_name, admin_pass):
        """Бизнес ақпаратын ЖӘНЕ алғашқы Админді сақтау"""
        try:
            cursor = self.conn.cursor()
            
            cursor.execute("DELETE FROM business_info")
            
            cursor.execute("""
                INSERT INTO business_info (business_name, niche, email, outlets_count, warehouses_count)
                VALUES (%s, %s, %s, %s, %s)
            """, (name, niche, email, outlets, warehouses))
            
            cursor.execute("""
                INSERT INTO employees (first_name, last_name, position, username, password, is_active)
                VALUES (%s, %s, %s, %s, %s, TRUE)
            """, ("Басты", "Админ", "Администратор", admin_name, admin_pass)) 

            self.conn.commit()
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Баптауларды сақтау қатесі: {e}")
            return False

    def get_locations(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT id, name FROM locations ORDER BY type, id")
            return cursor.fetchall()
        except:
            return []

    def check_credentials(self, username, password):
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT id, first_name, last_name, position 
                FROM employees 
                WHERE username = %s AND password = %s AND is_active = TRUE
            """, (username, password))
            return cursor.fetchone()
        except Exception as e:
            print(f"Кіру қатесі: {e}")
            return None

    def add_employee(self, fname, lname, pos, login, pwd):
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO employees (first_name, last_name, position, username, password)
                VALUES (%s, %s, %s, %s, %s)
            """, (fname, lname, pos, login, pwd))
            return True
        except Exception as e:
            print(f"Қызметкерді қосу қатесі: {e}")
            return False

    def add_incoming_doc(self, supplier_name, doc_date, doc_number, note, items, location_id):
        try:
            cursor = self.conn.cursor()
            
            cursor.execute("""
                INSERT INTO incoming_docs (supplier_name, doc_date, doc_number, total_amount, location_id, note)
                VALUES (%s, %s, %s, %s, %s, %s) RETURNING id
            """, (supplier_name, doc_date, doc_number, 0, location_id, note))
            
            doc_id = cursor.fetchone()[0]
            total_sum = 0
            
            for item in items:
                article = item.get('art', '') 
                barcode = item['barcode']
                qty = float(item['qty'])
                price_in = float(item['price_in'])
                price_out = float(item['price_out'])
                
                cursor.execute("""
                    SELECT id FROM inventory 
                    WHERE barcode = %s AND location_id = %s
                """, (barcode, location_id))
                res = cursor.fetchone()
                
                prod_id = None
                if res:
                    prod_id = res[0]
                    cursor.execute("""
                        UPDATE inventory 
                        SET qty = qty + %s, price_in = %s, price_out = %s 
                        WHERE id = %s
                    """, (qty, price_in, price_out, prod_id))
                else:
                    cursor.execute("""
                        INSERT INTO inventory (name, article, barcode, qty, price_in, price_out, location_id)
                        VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id
                    """, (item['name'], article, barcode, qty, price_in, price_out, location_id))
                    prod_id = cursor.fetchone()[0]

                summ = qty * price_in
                total_sum += summ
                
                cursor.execute("""
                    INSERT INTO incoming_items (doc_id, product_id, name, article, barcode, quantity, price_in, sum_total)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (doc_id, prod_id, item['name'], article, barcode, qty, price_in, summ))

            cursor.execute("UPDATE incoming_docs SET total_amount = %s WHERE id = %s", (total_sum, doc_id))
            
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Кіріс қатесі: {e}")
            return False

    def get_all_suppliers(self):
        try:
            with self.conn.cursor() as cursor:
                cursor.execute("""
                    SELECT DISTINCT supplier_name 
                    FROM incoming_docs 
                    WHERE supplier_name IS NOT NULL 
                      AND supplier_name != '' 
                      AND supplier_name != '0' 
                    ORDER BY supplier_name;
                """)
                suppliers = [row[0] for row in cursor.fetchall()]
                
                if not suppliers:
                    return ["Негізгі жеткізуші", "Жергілікті базар"] 
                
                return suppliers
        except Exception as e:
            print(f"Жеткізушілер тізімі қатесі: {e}")
            return []

    def get_product_by_barcode(self, barcode, location_id):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT id, name, article, barcode, qty, price_out, price_in 
            FROM inventory 
            WHERE barcode = %s AND location_id = %s
        """, (barcode, location_id))
        return cursor.fetchone()
    
    def get_product_by_id(self, product_id):
        """Тауарды оның ID-і бойынша дерекқордан алу"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT id, name, article, barcode, qty, price_out, price_in, location_id 
                FROM inventory 
                WHERE id = %s
            """, (product_id,))
            return cursor.fetchone()
        except Exception as e:
            print(f"Тауарды ID бойынша алу қатесі: {e}")
            return None
    
    def search_product_for_sale(self, text, location_id):
        with self.conn.cursor() as cursor:
            text = f"%{text}%"
            cursor.execute("""
                SELECT id, name, article, barcode, price_out, qty 
                FROM inventory 
                WHERE (barcode LIKE %s OR lower(name) LIKE lower(%s) OR article LIKE %s)
                AND location_id = %s
                LIMIT 1
            """, (text, text, text, location_id))
            return cursor.fetchone()

    def save_sale(self, location_id, cashier_name, payment_type, cart_items, total_sum):
        try:
            cursor = self.conn.cursor()
            
            import time
            check_num = f"CHK-{int(time.time())}"
            
            cursor.execute("""
                INSERT INTO sales (doc_number, total_sum, payment_type, cashier_name, location_id)
                VALUES (%s, %s, %s, %s, %s) RETURNING id
            """, (check_num, total_sum, payment_type, cashier_name, location_id))
            
            sale_id = cursor.fetchone()[0]
            
            for item in cart_items:
            # ТҮЗЕТІЛДІ: item['sum'] орнына (item['qty'] * item['price']) қолданамыз
                item_total = float(item['qty']) * float(item['price'])
                
                cursor.execute("""
                    INSERT INTO sale_items (sale_id, product_name, barcode, qty, price, total)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (sale_id, item['name'], item['barcode'], item['qty'], item['price'], item_total))
                
                # Қоймадан тауарды шегеру (location_id қолдану маңызды)
                cursor.execute("""
                    UPDATE inventory 
                    SET qty = qty - %s 
                    WHERE barcode = %s AND location_id = %s
                """, (item['qty'], item['barcode'], location_id))
                
                if cursor.rowcount == 0:
                    print(f"⚠️ НАЗАР АУДАРЫҢЫЗ: Тауар {item['barcode']} №1 қоймада табылмады, саны өзгермеді!")
                else:
                    print(f"✅ Есептен шығарылды {item['qty']} дана тауар {item['name']}")

            self.conn.commit()
            return True, check_num
            
        except Exception as e:
            print(f"Сату қатесі: {e}")
            self.conn.rollback()
            return False, str(e)

    def get_daily_sales_report(self, date_str):
        with self.conn.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    to_char(s.date_created, 'HH24:MI') as sale_time,
                    si.product_name,
                    si.barcode,
                    si.qty,
                    si.price,
                    0 as discount,
                    si.total
                FROM sale_items si
                JOIN sales s ON si.sale_id = s.id
                WHERE date(s.date_created) = %s
                ORDER BY s.date_created DESC
            """, (date_str,))
            return cursor.fetchall()
            
    def get_warehouse_state(self, location_id=None):
        try:
            cursor = self.conn.cursor()
            query = """
                SELECT 
                    i.id, i.name, i.barcode, i.article, i.qty, i.price_in, i.price_out,
                    l.name as loc_name
                FROM inventory i
                LEFT JOIN locations l ON i.location_id = l.id
            """
            if location_id and location_id != 0:
                query += f" WHERE i.location_id = {location_id}"
            query += " ORDER BY i.name"
            
            cursor.execute(query)
            return cursor.fetchall()
        except Exception as e:
            print(f"Қойма қатесі: {e}")
            return []
            
    def get_all_inventory(self):
        return self.get_warehouse_state()

    def update_product_details(self, p_id, name, article, barcode, qty, price_out, price_in):
        try:
            with self.conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE inventory
                    SET name=%s, article=%s, barcode=%s, qty=%s, price_out=%s, price_in=%s
                    WHERE id=%s;
                """, (name, article, barcode, qty, price_out, price_in, p_id))
            return True
        except:
            return False

    def process_writeoff(self, product_id, qty, reason):
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT price_in, location_id FROM inventory WHERE id = %s", (product_id,))
            res = cursor.fetchone()
            if not res: return False
            price_in, loc_id = res
            
            total_loss = float(price_in) * float(qty)
            cursor.execute("UPDATE inventory SET qty = qty - %s WHERE id = %s", (qty, product_id))
            
            cursor.execute("""
                INSERT INTO expenses (category, amount, location_id, date_added, comment, product_id, qty)
                VALUES (%s, %s, %s, CURRENT_DATE, %s, %s, %s)
            """, ("Тауарды есептен шығару", total_loss, loc_id, reason, product_id, qty))
            
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Есептен шығару қатесі: {e}")
            return False

    def get_all_writeoffs(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT e.id, i.name, i.barcode, e.comment, e.amount, e.date_added, e.qty, e.product_id
                FROM expenses e
                LEFT JOIN inventory i ON e.product_id = i.id
                WHERE e.category = 'Тауарды есептен шығару'
                ORDER BY e.date_added DESC
            """)
            return cursor.fetchall()
        except:
            return []
            
    def restore_item(self, writeoff_id, product_id, qty):
        try:
            cursor = self.conn.cursor()
            cursor.execute("UPDATE inventory SET qty = qty + %s WHERE id = %s", (qty, product_id))
            cursor.execute("DELETE FROM expenses WHERE id = %s", (writeoff_id,))
            return True
        except:
            self.conn.rollback()
            return False
            
    def delete_writeoff_permanently(self, writeoff_id):
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM expenses WHERE id = %s", (writeoff_id,))
            return True
        except:
            return False
            
    def get_currency_rates(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT code, name, rate, diff, last_updated FROM currency_rates ORDER BY code")
        return cursor.fetchall()
    
    def update_currency_rate(self, code, new_rate):
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT rate FROM currency_rates WHERE code = %s", (code,))
            old_rate = cursor.fetchone()[0]
            diff = float(new_rate) - float(old_rate)
            cursor.execute("""
                UPDATE currency_rates SET rate = %s, diff = %s, last_updated = CURRENT_TIMESTAMP WHERE code = %s
            """, (new_rate, diff, code))
            return True
        except:
            return False

    def get_banned_items(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT b.id, i.name, i.barcode, 'Жалпы', b.reason, b.date_added, 'Админ'
                FROM banned_goods b
                JOIN inventory i ON b.product_id = i.id
                ORDER BY b.date_added DESC
            """)
            return cursor.fetchall()
        except:
            return []
            
    def get_available_for_ban(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT id, name, barcode FROM inventory 
                WHERE id NOT IN (SELECT product_id FROM banned_goods)
                ORDER BY name
            """)
            return cursor.fetchall()
        except:
            return []

    def ban_item(self, product_id, reason):
        try:
            cursor = self.conn.cursor()
            cursor.execute("INSERT INTO banned_goods (product_id, reason) VALUES (%s, %s)", (product_id, reason))
            return True
        except:
            return False
            
    def unban_item(self, ban_id):
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM banned_goods WHERE id = %s", (ban_id,))
            return True
        except:
            return False
            
    def get_products_for_labels(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT name, barcode, price_out, article, qty FROM inventory WHERE qty > 0 ORDER BY name")
            return cursor.fetchall()
        except:
            return []
            
    def get_incoming_history(self):
        with self.conn.cursor() as cursor:
            query = """
                SELECT d.created_at, '00:00', i.name, i.barcode, d.supplier_name, d.doc_number,
                       i.quantity, i.price_in, 0, 'Админ'
                FROM incoming_items i
                JOIN incoming_docs d ON i.doc_id = d.id
                ORDER BY d.created_at DESC;
            """
            cursor.execute(query)
            return cursor.fetchall()
            
    def get_all_invoices(self):
        with self.conn.cursor() as cursor:
            query = """
                SELECT d.id, d.supplier_name, d.doc_date, d.total_amount, COUNT(i.id), 'Админ'
                FROM incoming_docs d
                LEFT JOIN incoming_items i ON d.id = i.doc_id
                GROUP BY d.id
                ORDER BY d.doc_date DESC;
            """
            cursor.execute(query)
            return cursor.fetchall()

    def get_invoice_items(self, doc_id):
        with self.conn.cursor() as cursor:
            cursor.execute("SELECT name, barcode, quantity, price_in, sum_total FROM incoming_items WHERE doc_id = %s", (doc_id,))
            return cursor.fetchall()
            
    def delete_invoice(self, doc_id):
        try:
            with self.conn.cursor() as cursor:
                cursor.execute("DELETE FROM incoming_items WHERE doc_id = %s", (doc_id,))
                cursor.execute("DELETE FROM incoming_docs WHERE id = %s", (doc_id,))
            return True
        except:
            return False
            
    def get_items_for_return(self):
        with self.conn.cursor() as cursor:
            query = """
                SELECT i.id, i.name, i.article, i.qty, 'Қойма', i.price_in 
                FROM inventory i WHERE i.qty > 0 ORDER BY i.name;
            """
            cursor.execute(query)
            return cursor.fetchall()
            
    def process_supplier_return(self, item_id, qty, reason):
        try:
            with self.conn.cursor() as cursor:
                cursor.execute("UPDATE inventory SET qty = qty - %s WHERE id = %s", (qty, item_id))
                cursor.execute("INSERT INTO supplier_returns (item_id, quantity, reason) VALUES (%s, %s, %s)", (item_id, qty, reason))
            return True
        except Exception as e:
            print(f"Қайтару қатесі: {e}")
            return False
            
    def get_supplier_returns_history(self):
        with self.conn.cursor() as cursor:
            query = """
                SELECT s.date_created, '00:00', 'Жеткізуші', i.name, i.barcode, s.quantity, i.price_in, s.reason, 'Админ'
                FROM supplier_returns s
                JOIN inventory i ON s.item_id = i.id
                ORDER BY s.date_created DESC;
            """
            cursor.execute(query)
            return cursor.fetchall()
            
        
    def get_all_suppliers_names(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT DISTINCT supplier_name FROM incoming_docs WHERE supplier_name IS NOT NULL")
        return [row[0] for row in cursor.fetchall()]

    def get_goods_by_period(self, date_start, date_end, supplier=None):
        cursor = self.conn.cursor()
        query = """
        SELECT d.doc_date, i.name, i.article, i.barcode, i.quantity, i.price_in, i.sum_total, d.supplier_name
        FROM incoming_items i
        JOIN incoming_docs d ON i.doc_id = d.id
        WHERE d.doc_date >= %s AND d.doc_date <= %s
        """
        params = [date_start, date_end]
        if supplier and supplier != "Барлық жеткізушілер":
            query += " AND d.supplier_name = %s"
            params.append(supplier)
        query += " ORDER BY d.doc_date DESC"
        cursor.execute(query, tuple(params))
        return cursor.fetchall()
        
    def get_all_manufacturers(self):
        with self.conn.cursor() as cursor:
            cursor.execute("SELECT id, name, country, description FROM manufacturers ORDER BY name;")
            return cursor.fetchall()

    def add_manufacturer(self, name, country, description):
        try:
            with self.conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO manufacturers (name, country, description) 
                    VALUES (%s, %s, %s)
                    ON CONFLICT (name) DO NOTHING;
                """, (name, country, description))
            return True
        except: return False

    def update_manufacturer(self, m_id, name, country, description):
        try:
            with self.conn.cursor() as cursor:
                cursor.execute("UPDATE manufacturers SET name=%s, country=%s, description=%s WHERE id=%s;", (name, country, description, m_id))
            return True
        except: return False

    def delete_manufacturer(self, m_id):
        try:
            with self.conn.cursor() as cursor:
                cursor.execute("DELETE FROM manufacturers WHERE id=%s;", (m_id,))
            return True
        except: return False

    def add_financial_doc(self, doc_type, category, amount, description):
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO financial_docs (doc_type, category, amount, description)
                VALUES (%s, %s, %s, %s)
            """, (doc_type, category, amount, description))
            return True
        except:
            return False
            
    def add_discount(self, name, dtype, value, min_sum, desc):
        try:
            cursor = self.conn.cursor()
            cursor.execute("INSERT INTO discounts (name, type, value, min_sum, description) VALUES (%s, %s, %s, %s, %s)", (name, dtype, value, min_sum, desc))
            return True
        except:
            return False

    def get_all_discounts(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT id, name, type, value, min_sum FROM discounts ORDER BY id DESC")
        return cursor.fetchall()
        
    def delete_discount(self, discount_id):
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM discounts WHERE id = %s", (discount_id,))
            return True
        except:
            return False
            
    def add_promotion(self, name, start, end, percent, desc, product_ids):
        try:
            cursor = self.conn.cursor()
            cursor.execute("INSERT INTO promotions (name, start_date, end_date, discount_percent, description) VALUES (%s, %s, %s, %s, %s) RETURNING id", (name, start, end, percent, desc))
            promo_id = cursor.fetchone()[0]
            if product_ids:
                args = [(promo_id, pid) for pid in product_ids]
                cursor.executemany("INSERT INTO promotion_products (promotion_id, product_id) VALUES (%s, %s)", args)
            return True
        except:
            return False
            
    def get_active_promotions(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT id, name, start_date, end_date, discount_percent FROM promotions ORDER BY id DESC")
            promos = cursor.fetchall()
            result = []
            for p in promos:
                cursor.execute("SELECT product_id FROM promotion_products WHERE promotion_id = %s", (p[0],))
                prod_ids = [row[0] for row in cursor.fetchall()]
                result.append(p + (prod_ids,)) 
            return result
        except:
            return []
            
    def delete_promotion(self, promo_id):
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM promotions WHERE id = %s", (promo_id,))
            return True
        except:
            return False
        
    def get_items_for_printing(self):
        try:
            cursor = self.conn.cursor()
            query = """
                SELECT 
                    name, 
                    barcode, 
                    price_out, 
                    qty, 
                    article
                FROM inventory 
                WHERE qty > 0 
                ORDER BY name
            """
            cursor.execute(query)
            return cursor.fetchall()
        except Exception as e:
            print(f"Басу үшін тауарларды алу қатесі: {e}")
            return []
        
    def get_items_with_stock(self):
        try:
            cursor = self.conn.cursor()
            query = """
                SELECT 
                    i.id, 
                    i.name, 
                    COALESCE(i.article, '') as article, 
                    i.qty, 
                    l.name as loc_name,
                    i.price_in
                FROM inventory i
                LEFT JOIN locations l ON i.location_id = l.id
                WHERE i.qty > 0 
                ORDER BY i.name
            """
            cursor.execute(query)
            return cursor.fetchall()
        except Exception as e:
            print(f"Есептен шығару үшін тауарларды алу қатесі: {e}")
            return []
        
    def get_all_suppliers_summary(self):
        try:
            cursor = self.conn.cursor()
            query = """
                SELECT 
                    supplier_name, 
                    COUNT(id) as doc_count, 
                    COALESCE(SUM(total_amount), 0) as total_money,
                    MAX(doc_date) as last_date
                FROM incoming_docs
                WHERE supplier_name IS NOT NULL AND supplier_name != ''
                GROUP BY supplier_name
                ORDER BY last_date DESC
            """
            cursor.execute(query)
            return cursor.fetchall()
        except Exception as e:
            print(f"Жеткізушілерді алу қатесі: {e}")
            return []
        
    def save_document_header(self, supplier_name, location_id):
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO incoming_docs (supplier_name, location_id, doc_date, total_amount)
                VALUES (%s, %s, CURRENT_DATE, 0) 
                RETURNING id
            """, (supplier_name, location_id))
            
            doc_id = cursor.fetchone()[0]
            self.conn.commit() 
            return doc_id
        except Exception as e:
            self.conn.rollback()
            print(f"Құжатты құру қатесі: {e}")
            raise e
        
    def get_last_sales(self, limit=50):
        try:
            cursor = self.conn.cursor()
            query = """
                SELECT 
                    s.id, 
                    COALESCE(s.doc_number, 'Чек №' || s.id), 
                    to_char(s.date_created, 'DD.MM.YYYY HH24:MI') as s_date, 
                    s.total_sum, 
                    COALESCE(s.payment_type, 'Көрсетілмеген'),
                    (SELECT COUNT(*) FROM sale_items si WHERE si.sale_id = s.id) as items_count
                FROM sales s
                WHERE s.total_sum > 0 
                ORDER BY s.id DESC
                LIMIT %s
            """
            cursor.execute(query, (limit,))
            return cursor.fetchall()
        except Exception as e:
            print(f"Тарихты алу қатесі: {e}")
            return []

    def get_sale_details(self, sale_id):
        try:
            cursor = self.conn.cursor()
            query = """
                SELECT product_name, barcode, qty, price, total, id
                FROM sale_items
                WHERE sale_id = %s
            """
            cursor.execute(query, (sale_id,))
            return cursor.fetchall()
        except Exception as e:
            print(f"Детальдар қатесі: {e}")
            return []

    def process_customer_return(self, sale_id, items_to_return):
        try:
            cursor = self.conn.cursor()
            
            cursor.execute("SELECT location_id FROM sales WHERE id = %s", (sale_id,))
            res = cursor.fetchone()
            sale_location_id = res[0] if res else 1 
            
            for item in items_to_return:
                cursor.execute("""
                    UPDATE inventory 
                    SET qty = qty + %s 
                    WHERE barcode = %s AND location_id = 1
                """, (item['qty'], item['barcode']))
                
                if cursor.rowcount == 0:
                     print(f"⚠️ НАЗАР АУДАРЫҢЫЗ: Тауарды қайтаратын жер жоқ {item['barcode']} (№1 қоймада жоқ)")
                else:
                     print(f"✅ Тауар {item['barcode']} қоймаға қайтарылды (+{item['qty']} дана)")

            total_return = sum(i['qty'] * i['price'] for i in items_to_return)
            
            cursor.execute("""
                INSERT INTO sales (doc_number, total_sum, payment_type, cashier_name, location_id)
                VALUES (%s, %s, 'ҚАЙТАРУ', 'Жүйе', %s)
            """, (f"RET-{sale_id}", -total_return, sale_location_id))
            
            self.conn.commit()
            return True
            
        except Exception as e:
            print(f"Қайтаруды ресімдеу қатесі: {e}")
            self.conn.rollback()
            return False
        
    def get_period_stats(self, start_date, end_date):
        stats = {
            'sales_count': 0, 'revenue': 0.0, 'income_sum': 0.0,
            'profit': 0.0, 'profit_sum': 0.0, 'avg_check': 0.0,
            'ret_sum': 0.0, 'ret_qty': 0.0, 'sale_qty': 0.0,
            'expenses_sum': 0.0, 'inc_qty': 0.0, 'inc_sum': 0.0,
            'sale_sum': 0.0, 'net_profit': 0.0
        }

        try:
            cursor = self.conn.cursor()

            # 1. ЖАЛПЫ САТЫЛЫМДАР (Қайтарусыз)
            cursor.execute("""
                SELECT COUNT(DISTINCT id), COALESCE(SUM(total_sum), 0)
                FROM sales WHERE date_created::date BETWEEN %s AND %s AND total_sum > 0
            """, (start_date, end_date))
            res = cursor.fetchone()
            stats['sales_count'] = res[0] or 0
            stats['sale_sum'] = float(res[1] or 0)

            # 2. ҚАЙТАРУЛАР (ABS арқылы оң сан қылып аламыз)
            cursor.execute("""
                SELECT ABS(COALESCE(SUM(total_sum), 0))
                FROM sales WHERE date_created::date BETWEEN %s AND %s AND total_sum < 0
            """, (start_date, end_date))
            stats['ret_sum'] = float(cursor.fetchone()[0] or 0)

            # 3. НАҚТЫ ПАЙДА (Сатылған тауардың үстеме ақысы)
            cursor.execute("""
                SELECT SUM((si.price - COALESCE(inv.price_in, 0)) * si.qty)
                FROM sale_items si
                JOIN sales s ON si.sale_id = s.id
                LEFT JOIN inventory inv ON si.barcode = inv.barcode AND inv.location_id = s.location_id
                WHERE s.date_created::date BETWEEN %s AND %s
            """, (start_date, end_date))
            stats['profit_sum'] = float(cursor.fetchone()[0] or 0)

            # 4. ТАУАР КІРІСІ (Закуп - бұл тек мәлімет үшін, табыстан алынбайды)
            cursor.execute("""
                SELECT COALESCE(SUM(quantity), 0), COALESCE(SUM(sum_total), 0)
                FROM incoming_items ii
                JOIN incoming_docs d ON ii.doc_id = d.id
                WHERE d.doc_date BETWEEN %s AND %s
            """, (start_date, end_date))
            res_inc = cursor.fetchone()
            stats['inc_qty'] = float(res_inc[0] or 0)
            stats['inc_sum'] = float(res_inc[1] or 0) # Бұл ақша табыстан шегерілмейді!

            # 5. ШЫҒЫНДАР (Кассадан алынған ақша, т.б.)
            cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE date_added BETWEEN %s AND %s", (start_date, end_date))
            stats['expenses_sum'] = float(cursor.fetchone()[0] or 0)

            # 6. ҚОРЫТЫНДЫ (Есептеу формуласы)
            # ТҮЗЕТІЛДІ: Табыс тек "Сату - Қайтару"
            stats['income_sum'] = stats['sale_sum'] - stats['ret_sum'] 
            
            # Таза пайда: Саудадан түскен пайда - Шығындар
            stats['net_profit'] = stats['profit_sum'] - stats['expenses_sum']

            if stats['sales_count'] > 0:
                stats['avg_check'] = stats['income_sum'] / stats['sales_count']

            return stats

        except Exception as e:
            print(f"Статистика алу қатесі: {e}")
            return stats

    def get_supplier_history(self, supplier_name):
        """Белгілі бір жеткізуші бойынша кіріс құжаттарының тарихын алу"""
        try:
            cursor = self.conn.cursor()
            query = """
                SELECT doc_date, doc_number, total_amount
                FROM incoming_docs
                WHERE supplier_name = %s
                ORDER BY doc_date DESC
            """
            cursor.execute(query, (supplier_name,))
            return cursor.fetchall()
        except Exception as e:
            print(f"Жеткізуші тарихын алу қатесі: {e}")
            return []
        
    def create_backup(self, save_path):
        """Дерекқордың сақтық көшірмесін жасау"""
        try:
            # PostgreSQL-ге кіру үшін парольді уақытша ортаға (environment) орнатамыз
            os.environ['PGPASSWORD'] = self.db_params['password']
            
            
            dump_cmd = [
                'pg_dump',
                '-h', self.db_params['host'],
                '-U', self.db_params['user'],
                '-p', str(self.db_params['port']),
                '-d', self.db_params['dbname'],
                '-f', save_path
            ]
            
            # Команданы орындау
            result = subprocess.run(dump_cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                return True, "Көшірме сәтті жасалды!"
            else:
                return False, f"Қате: {result.stderr}"
                
        except Exception as e:
            return False, str(e)
        finally:
            # Қауіпсіздік үшін парольді ортадан өшіреміз
            if 'PGPASSWORD' in os.environ:
                del os.environ['PGPASSWORD']    