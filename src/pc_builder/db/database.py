import sqlite3
import os
from ..utils.logger import with_logging

class DatabaseManager:
    def __init__(self, db_name="pc_components.db"):
        self.db_path = db_name 
        self._init_db()

    @with_logging(level=10)
    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS components (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    external_number INTEGER,
                    name TEXT NOT NULL,
                    price TEXT,
                    is_active BOOLEAN DEFAULT 1
                )
            """)
            
            cursor.execute(""" 
                CREATE TABLE IF NOT EXISTS attributes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    component_id INTEGER NOT NULL,
                    key TEXT NOT NULL,
                    value TEXT NOT NULL,
                    FOREIGN KEY (component_id) REFERENCES components (id) ON DELETE CASCADE
                )
            """)
            
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_category ON components(category)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_attr_key ON attributes(key)")
            
            conn.commit()

    @with_logging()
    def save_component(self, category: str, external_number: int, name: str, price: str, attributes: dict):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("SELECT id FROM components WHERE category=? AND external_number=?", 
                           (category, external_number))
            result = cursor.fetchone()
            
            if result:
                comp_id = result[0]
                cursor.execute("UPDATE components SET price=?, is_active=1, name=? WHERE id=?", 
                               (price, name, comp_id))
                cursor.execute("DELETE FROM attributes WHERE component_id=?", (comp_id,))
            else:
                cursor.execute("""
                    INSERT INTO components (category, external_number, name, price)
                    VALUES (?, ?, ?, ?)
                """, (category, external_number, name, price))
                comp_id = cursor.lastrowid

            for key, value in attributes.items():
                if value and value != 'Не вказано':
                    cursor.execute("""
                        INSERT INTO attributes (component_id, key, value)
                        VALUES (?, ?, ?)
                    """, (comp_id, key, value))
            
            conn.commit()