from database import Database

db = Database()
cursor = db.conn.cursor()

try:
    print("Удаляем таблицы продаж...")
    cursor.execute("DROP TABLE IF EXISTS sale_items CASCADE;")
    cursor.execute("DROP TABLE IF EXISTS sales CASCADE;")
    db.conn.commit()
    print("✅ Успешно! Таблицы удалены. При следующем запуске они создадутся правильно.")
except Exception as e:
    print(f"Ошибка: {e}")