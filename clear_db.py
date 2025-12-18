import psycopg2

# Твои настройки подключения
DB_CONFIG = {
    "dbname": "zhandos",    
    "user": "postgres",      
    "password": "1212", 
    "host": "localhost",
    "port": "5432"
}

try:
    print("Подключение к базе данных...")
    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = True # Чтобы изменения применились сразу
    
    with conn.cursor() as cursor:
        print("Очистка таблиц...")
        
        # TRUNCATE удаляет все строки намного быстрее, чем DELETE.
        # RESTART IDENTITY сбрасывает счетчики ID обратно к 1.
        # CASCADE нужен, чтобы удалить связанные данные (товары привязаны к документам).
        
        cursor.execute("TRUNCATE TABLE incoming_docs RESTART IDENTITY CASCADE;")
        
        # Таблица incoming_items очистится автоматически из-за CASCADE, 
        # но для надежности и сброса её ID можно добавить и её:
        cursor.execute("TRUNCATE TABLE incoming_items RESTART IDENTITY CASCADE;")
        
        print("Успешно! Все таблицы очищены, ID сброшены.")

    conn.close()

except Exception as e:
    print(f"Ошибка при очистке: {e}")