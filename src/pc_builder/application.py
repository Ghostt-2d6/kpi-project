import os
import json
import asyncio
import threading
from datetime import datetime
import customtkinter as ctk
from .utils.event_emitter import EventEmitter

from .db.database import DatabaseManager
from .core.compatibility import CompatibilityChecker
from .parsers.manager import ScrapingManager

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

CATEGORIES = {
    "cpu": "Процесор",
    "mb": "Материнська плата",
    "ram": "Оперативна пам'ять",
    "gpu": "Відеокарта",
    "psu": "Блок живлення",
    "clr": "Охолодження",
    "ssd": "SSD Накопичувач",
    "hdd": "Жорсткий диск (HDD)",
    "case": "Корпус",
    "trm": "Термопаста"
}

class PCBuilderApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("PC Builder - Конфігуратор")
        self.geometry("1100x700")
        self.minsize(900, 600)

        self.db = DatabaseManager()
        self.compatibility = CompatibilityChecker(self.db)

        self.emitter = EventEmitter()
        self.emitter.on("category_done", self.on_category_parsed)
        self.emitter.on("parsing_complete", self.on_parsing_complete)
        
        self.selected_components = {}  # {category: external_number}
        self.components_ui = {}        # {category: combobox_widget}
        
        self.setup_ui()

    def setup_ui(self):
        # Ліве навігаційне меню
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.pack(side="left", fill="y")
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="PC Builder", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.pack(pady=(20, 30), padx=20)
        
        self.btn_home = ctk.CTkButton(self.sidebar_frame, text="Головна", command=self.show_home_screen)
        self.btn_home.pack(pady=10, padx=20)
        
        self.btn_build = ctk.CTkButton(self.sidebar_frame, text="Конфігуратор", command=self.show_build_screen)
        self.btn_build.pack(pady=10, padx=20)
        
        self.btn_presets = ctk.CTkButton(self.sidebar_frame, text="Мої Пресети", command=self.show_presets_screen)
        self.btn_presets.pack(pady=10, padx=20)

        # Контейнер для екранів
        self.main_container = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_container.pack(side="right", fill="both", expand=True)

        # Створення екранів
        self.home_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.build_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.presets_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")

        self.setup_home_screen()
        self.setup_build_screen()
        self.setup_presets_screen()

        self.show_home_screen()

    def show_home_screen(self):
        self.build_frame.pack_forget()
        self.presets_frame.pack_forget()
        self.home_frame.pack(fill="both", expand=True)

    def show_build_screen(self):
        self.home_frame.pack_forget()
        self.presets_frame.pack_forget()
        self.build_frame.pack(fill="both", expand=True)

    def show_presets_screen(self):
        self.home_frame.pack_forget()
        self.build_frame.pack_forget()
        self.refresh_presets_list()
        self.presets_frame.pack(fill="both", expand=True)

    def setup_home_screen(self):
        label = ctk.CTkLabel(self.home_frame, text="PC Builder", font=ctk.CTkFont(size=28, weight="bold"))
        label.pack(pady=(50, 20))

        last_updated = "Ніколи"
        if os.path.exists(self.db.db_path):
            mod_time = os.path.getmtime(self.db.db_path)
            last_updated = datetime.fromtimestamp(mod_time).strftime('%Y-%m-%d %H:%M')

        self.db_status_label = ctk.CTkLabel(self.home_frame, text=f"Останнє оновлення каталогу: {last_updated}", text_color="gray")
        self.db_status_label.pack(pady=10)

        start_btn = ctk.CTkButton(self.home_frame, text="Почати збірку", font=ctk.CTkFont(size=16), height=40, command=self.show_build_screen)
        start_btn.pack(pady=20)

        update_btn = ctk.CTkButton(self.home_frame, text="Оновити каталог з інтернету", fg_color="#b23b3b", hover_color="#8b2e2e", command=self.start_background_parsing)
        update_btn.pack(pady=10)

    def start_background_parsing(self):
        self.db_status_label.configure(text="Статус: Парсинг запущено (це може зайняти час)...", text_color="orange")
        
        def run_parser():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            manager = ScrapingManager(self.db, self.emitter)
            manager.schedule_all_background()
            
            async def process_all():
                while not manager.queue.is_empty():
                    await manager.run_lowest_priority()
                    
            loop.run_until_complete(process_all())

            self.emitter.emit("parsing_complete")
            
            self.after(0, lambda: self.db_status_label.configure(text="Статус: Базу успішно оновлено!", text_color="green"))
            
        threading.Thread(target=run_parser, daemon=True).start()

    def setup_build_screen(self):
        left_panel = ctk.CTkScrollableFrame(self.build_frame, width=450)
        left_panel.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        right_panel = ctk.CTkFrame(self.build_frame, width=400)
        right_panel.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(left_panel, text="Вибір комплектуючих", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(0, 10))

        for cat_code, cat_name in CATEGORIES.items():
            frame = ctk.CTkFrame(left_panel, fg_color="transparent")
            frame.pack(fill="x", pady=5)
            
            ctk.CTkLabel(frame, text=cat_name, anchor="w").pack(side="left", padx=5)
            
            combo = ctk.CTkComboBox(frame, width=250, values=["Почніть вводити назву..."])
            combo.pack(side="right", padx=5)
            
            combo.bind("<KeyRelease>", lambda e, c=combo, cat=cat_code: self.search_components(e, c, cat))
            combo.configure(command=lambda choice, cat=cat_code: self.on_component_select(choice, cat))
            
            self.components_ui[cat_code] = combo

        ctk.CTkLabel(right_panel, text="Ваша збірка", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(10, 5))
        
        self.price_label = ctk.CTkLabel(right_panel, text="Загальна ціна: 0 грн", text_color="#28a745", font=ctk.CTkFont(size=16, weight="bold"))
        self.price_label.pack(pady=5)
        
        self.warnings_text = ctk.CTkTextbox(right_panel, height=150, text_color="#ffc107")
        self.warnings_text.pack(fill="x", padx=10, pady=10)
        self.warnings_text.insert("0.0", "Оберіть компоненти для перевірки сумісності.")
        self.warnings_text.configure(state="disabled")

        self.summary_text = ctk.CTkTextbox(right_panel)
        self.summary_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        save_btn = ctk.CTkButton(right_panel, text="Зберегти пресет", command=self.save_preset)
        save_btn.pack(pady=10)

    def search_components(self, event, combobox, category):
        query = combobox.get()
        if len(query) < 2:
            return
            
        import sqlite3
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT external_number, name, price FROM components 
                WHERE category=? AND name LIKE ? LIMIT 15
            """, (category, f"%{query}%"))
            results = cursor.fetchall()

        if results:
            values = [f"[{r[0]}] {r[1]} ({r[2]} грн)" for r in results]
            combobox.configure(values=values)
            combobox.event_generate('<Down>')

    def on_component_select(self, choice, category):
        if not choice.startswith("["): return
        
        ext_num = int(choice.split("]")[0][1:])
        
        import sqlite3
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM components WHERE external_number=?", (ext_num,))
            db_id = cursor.fetchone()[0]

        self.selected_components[category] = db_id
        
        warnings = self.compatibility.analyze_build(self.selected_components)
        self.warnings_text.configure(state="normal")
        self.warnings_text.delete("0.0", "end")
        self.warnings_text.insert("0.0", "\n".join(warnings))
        self.warnings_text.configure(state="disabled")

        self.update_summary_and_price()

    def update_summary_and_price(self):
        summary_lines = []
        total_price = 0
        
        import sqlite3
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            for cat, comp_id in self.selected_components.items():
                cursor.execute("SELECT name, price FROM components WHERE id=?", (comp_id,))
                res = cursor.fetchone()
                if res:
                    name, price_str = res
                    summary_lines.append(f"{CATEGORIES[cat]}: {name}")
                    try:
                        clean_price = "".join(c for c in price_str.split(" ")[1] if c.isdigit())
                        total_price += int(clean_price)
                    except:
                        pass
        
        self.summary_text.delete("0.0", "end")
        self.summary_text.insert("0.0", "\n".join(summary_lines))
        self.price_label.configure(text=f"Орієнтовна ціна: ~{total_price} грн")

    def setup_presets_screen(self):
        ctk.CTkLabel(self.presets_frame, text="Збережені збірки", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=20)
        self.presets_scroll = ctk.CTkScrollableFrame(self.presets_frame)
        self.presets_scroll.pack(fill="both", expand=True, padx=20, pady=20)

    def save_preset(self):
        if not self.selected_components:
            return
            
        preset_data = self.summary_text.get("0.0", "end").strip()
        price_data = self.price_label.cget("text")
        
        preset = {
            "date": datetime.now().strftime('%Y-%m-%d %H:%M'),
            "components": preset_data,
            "price": price_data
        }
        
        presets_list = []
        if os.path.exists("presets.json"):
            with open("presets.json", "r", encoding="utf-8") as f:
                presets_list = json.load(f)
                
        presets_list.append(preset)
        
        with open("presets.json", "w", encoding="utf-8") as f:
            json.dump(presets_list, f, ensure_ascii=False, indent=4)
            
        self.warnings_text.configure(state="normal")
        self.warnings_text.insert("end", "\nПресет успішно збережено!")
        self.warnings_text.configure(state="disabled")

    def on_category_parsed(self, category_name):
        text_name = CATEGORIES.get(category_name, category_name)
        self.after(0, lambda: self.db_status_label.configure(
            text=f"Статус: Оновлено категорію '{text_name}'...", text_color="orange"
        ))

    def on_parsing_complete(self):
        self.after(0, lambda: self.db_status_label.configure(
            text="Статус: Базу успішно оновлено!", text_color="green"
        ))

    def refresh_presets_list(self):
        for widget in self.presets_scroll.winfo_children():
            widget.destroy()
            
        if not os.path.exists("presets.json"):
            ctk.CTkLabel(self.presets_scroll, text="У вас ще немає збережених збірок.").pack(pady=20)
            return
            
        with open("presets.json", "r", encoding="utf-8") as f:
            presets = json.load(f)
            
        for p in reversed(presets):
            frame = ctk.CTkFrame(self.presets_scroll)
            frame.pack(fill="x", pady=10, padx=10)
            
            header = f"Збірка від {p['date']} | {p['price']}"
            ctk.CTkLabel(frame, text=header, font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(10, 5))
            
            text = ctk.CTkTextbox(frame, height=100)
            text.pack(fill="x", padx=10, pady=(0, 10))
            text.insert("0.0", p['components'])
            text.configure(state="disabled")

if __name__ == "__main__":
    app = PCBuilderApp()
    app.mainloop()