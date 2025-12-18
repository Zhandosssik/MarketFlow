from database import Database

def drop_all_tables():
    print("⚠️  НАЗАР АУДАРЫҢЫЗ! Бұл скрипт барлық кестелерді ТОЛЫҚ ӨШІРЕДІ (DROP)!")
    confirm = input("Жалғастыру үшін 'DELETE' деп жазып, Enter басыңыз: ")
    
    if confirm != "DELETE":
        print("Операция тоқтатылды.")
        return

    db = Database()
    cursor = db.conn.cursor()

    # Кестелерді толық жою (қайта құрылуы үшін)
    tables = [
        "sale_items", "sales", "incoming_items", "incoming_docs", 
        "expenses", "banned_goods", "supplier_returns", 
        "promotion_products", "promotions", "discounts", 
        "financial_docs", "inventory", "employees", 
        "locations", "business_info", "manufacturers", "currency_rates"
    ]

    try:
        for table in tables:
            cursor.execute(f"DROP TABLE IF EXISTS {table} CASCADE;")
            print(f"❌ Кесте жойылды: {table}")

        db.conn.commit()
        print("\n✅ Барлық кестелер жойылды. Енді бағдарламаны қосқанда олар дұрыс құрылады.")

    except Exception as e:
        db.conn.rollback()
        print(f"Қате: {e}")

if __name__ == "__main__":
    drop_all_tables()