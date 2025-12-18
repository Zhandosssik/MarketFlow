import psycopg2

# Ваши настройки
DB_CONFIG = {
    "dbname": "zhandos",    
    "user": "postgres",      
    "password": "1212", 
    "host": "localhost",
    "port": "5432"
}

def create_zero_location():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.autocommit = True
        cursor = conn.cursor()

        print("Проверяем наличие локации ID=0...")
        
        # Пытаемся вставить Магазин №0 вручную
        # ON CONFLICT DO NOTHING означает: "если уже есть, не ругайся"
        cursor.execute("""
            INSERT INTO locations (id, name, type) 
            VALUES (0, 'Главный офис (Системный)', 'office')
            ON CONFLICT (id) DO NOTHING;
        """)
        
        print("✅ УСПЕШНО! Локация ID=0 создана (или уже была).")
        print("Теперь ошибки 'Key (location_id)=(0)' не будет.")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    create_zero_location()