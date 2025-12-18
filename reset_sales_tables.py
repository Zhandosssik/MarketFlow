from database import Database

# Подключаемся к базе
db = Database()
cursor = db.conn.cursor()

try:
    print("--- Очистка старых таблиц продаж ---")
    
    # Удаляем таблицу товаров в чеках (зависимую)
    cursor.execute("DROP TABLE IF EXISTS sale_items CASCADE;")
    print("Таблица 'sale_items' удалена.")
    
    # Удаляем таблицу самих чеков
    cursor.execute("DROP TABLE IF EXISTS sales CASCADE;")
    print("Таблица 'sales' удалена.")
    
    db.conn.commit()
    print("\n✅ УСПЕШНО! Старые таблицы удалены.")
    print("Теперь запустите вашу основную программу (FirstWindow.py или main.py).")
    print("Она автоматически создаст новые таблицы с правильной колонкой 'qty'.")

except Exception as e:
    print(f"\n❌ Ошибка при удалении: {e}")