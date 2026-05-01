import sqlite3
import os

db_path = "pc_components.db"

if not os.path.exists(db_path):
    print("Бази даних не існує.")
else:
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM components")
        count = cursor.fetchone()[0]
        print(f"Всього товарів у базі: {count}")
        
        cursor.execute("SELECT category, COUNT(*) FROM components GROUP BY category")
        categories = cursor.fetchall()
        if categories:
            print("\nПо категоріях:")
            for cat, qty in categories:
                print(f" - {cat}: {qty} шт.")
        else:
            print("Жодної категорії не знайдено.")