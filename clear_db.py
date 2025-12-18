from database import Database

def clear_data_only():
    print("⚠️  НАЗАР АУДАРЫҢЫЗ! Бұл операция барлық деректерді тазартады, бірақ кестелер қалады!")
    confirm = input("Жалғастыру үшін 'YES' деп жазып, Enter басыңыз: ")
    
    if confirm != "YES":
        print("Операция тоқтатылды.")
        return

    db = Database()
    cursor = db.conn.cursor()

    # Тазартылатын кестелер тізімі
    tables = [
        "sale_items",
        "sales",
        "incoming_items",
        "incoming_docs",
        "expenses",
        "banned_goods",
        "supplier_returns",
        "promotion_products",
        "promotions",
        "discounts",
        "financial_docs",
        "inventory",
        "employees",
        "locations",
        "business_info",
        "manufacturers",
        "currency_rates"
    ]

    try:
        print("\n--- Деректерді тазарту басталды ---")
        
        for table in tables:
            # TRUNCATE - кестені тазартады
            # RESTART IDENTITY - ID санауышты 1-ден қайта бастайды
            # CASCADE - байланысқан деректерді де тазартады
            sql = f"TRUNCATE TABLE {table} RESTART IDENTITY CASCADE;"
            cursor.execute(sql)
            print(f"🧹 Тазартылды: {table}")

        db.conn.commit()
        print("\n✅ СӘТТІ! Барлық деректер өшірілді, кестелер орнында.")

        # Қажет болса, әдепкі валюталарды қайта қосуға болады
        # db._init_currencies(cursor)
        # db.conn.commit()
        # print("💵 Әдепкі валюталар қайта енгізілді.")

    except Exception as e:
        db.conn.rollback()
        print(f"\n❌ Қате орын алды: {e}")
    finally:
        cursor.close()
        db.conn.close()

if __name__ == "__main__":
    clear_data_only()