from database import Database

db = Database()
cursor = db.conn.cursor()

try:
    # Добавляем колонки для хранения ID товара и количества при списании
    cursor.execute("ALTER TABLE expenses ADD COLUMN product_id INTEGER;")
    cursor.execute("ALTER TABLE expenses ADD COLUMN qty INTEGER DEFAULT 0;")
    db.conn.commit()
    print("Успех! Колонки добавлены.")
except Exception as e:
    print(f"Ошибка (возможно колонки уже есть): {e}")