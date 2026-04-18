import sqlite3
from typing import List, Dict, Optional
from ..db.database import DatabaseManager
from ..utils.memoization import lru_memoize

class CompatibilityChecker:
    """Клас для перевірки сумісності обраних компонентів."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_path = db_manager.db_path

    def _get_attribute(self, component_id: int, key_name: str) -> Optional[str]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT value FROM attributes WHERE component_id=? AND key LIKE ?", 
                (component_id, f"%{key_name}%")
            )
            result = cursor.fetchone()
            return result[0] if result else None

    @lru_memoize(maxsize=200)
    def check_cpu_mb_compatibility(self, cpu_id: int, mb_id: int) -> List[str]:
        warnings = []
        cpu_socket = self._get_attribute(cpu_id, "Socket")
        mb_socket = self._get_attribute(mb_id, "Socket")

        if not cpu_socket or cpu_socket == "Не вказано":
            warnings.append("У процесора не вказано Socket. Перевірте сумісність на сайті виробника.")
        elif not mb_socket or mb_socket == "Не вказано":
            warnings.append("У материнської плати не вказано Socket. Перевірте сумісність самостійно.")
        else:
            cpu_s = cpu_socket.lower().replace("socket", "").replace("s", "").strip()
            mb_s = mb_socket.lower().replace("socket", "").replace("s", "").strip()
            
            if cpu_s not in mb_s and mb_s not in cpu_s:
                warnings.append(f"Несумісність: Процесор ({cpu_socket}) не підходить до плати ({mb_socket}).")
                
        return warnings

    @lru_memoize(maxsize=200)
    def check_mb_ram_compatibility(self, mb_id: int, ram_id: int) -> List[str]:
        warnings = []
        mb_ram_slots = self._get_attribute(mb_id, "Слоти пам'яті") 
        ram_type = self._get_attribute(ram_id, "Тип")

        if not mb_ram_slots or mb_ram_slots == "Не вказано":
            warnings.append("Невідомий тип підтримуваної пам'яті на материнській платі.")
        elif not ram_type or ram_type == "Не вказано":
            warnings.append("Невідомий тип оперативної пам'яті.")
        else:
            if ram_type.lower() not in mb_ram_slots.lower():
                warnings.append(f"Несумісність: Плата підтримує {mb_ram_slots}, а обрано пам'ять {ram_type}.")

        return warnings

    def analyze_build(self, selected_components: Dict[str, int]) -> List[str]:
        all_warnings = []
        
        cpu_id = selected_components.get("cpu")
        mb_id = selected_components.get("mb")
        ram_id = selected_components.get("ram")

        if cpu_id and mb_id:
            all_warnings.extend(self.check_cpu_mb_compatibility(cpu_id, mb_id))
            
        if mb_id and ram_id:
            all_warnings.extend(self.check_mb_ram_compatibility(mb_id, ram_id))

        if not all_warnings:
            all_warnings.append("Усі обрані компоненти виглядають сумісними.")

        return all_warnings