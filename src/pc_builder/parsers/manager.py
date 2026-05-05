import asyncio
from typing import List, Type
from ..utils.logger import with_logging
from ..utils.proxy import AuthProxy
from ..utils.priority_queue import BiDirectionalPriorityQueue
from ..db.database import DatabaseManager
from ..utils.event_emitter import EventEmitter

from .component_parsers import (
    AccParser, CaseParser, ClrParser, CpuParser, GpuParser, HddParser, 
    MbParser, OpticParser, OtherParser, PciParser, PsuParser, RamParser, 
    ScrdParser, SsdParser, StrgParser, TrmParser
)

class ScrapingManager:
    def __init__(self, db_manager: DatabaseManager, emitter: EventEmitter | None = None):
        self.db = db_manager
        self.proxy = AuthProxy()
        self.queue = BiDirectionalPriorityQueue()
        self.emitter = emitter or EventEmitter()
        
        self.parsers_map = {
            "acc": AccParser, "case": CaseParser, "clr": ClrParser, "cpu": CpuParser,
            "gpu": GpuParser, "hdd": HddParser, "mb": MbParser, "optic": OpticParser,
            "other": OtherParser, "pci": PciParser, "psu": PsuParser, "ram": RamParser,
            "scrd": ScrdParser, "ssd": SsdParser, "strg": StrgParser, "trm": TrmParser
        }

    def schedule_parsing(self, category: str, priority: int = 5):
        """
        Додає завдання в чергу. 
        priority=1 - терміново, priority=10 - фонове оновлення.
        """
        if category in self.parsers_map:
            parser_class = self.parsers_map[category]
            self.queue.push(priority, parser_class)

    def schedule_all_background(self):
        for category in self.parsers_map.keys():
            self.schedule_parsing(category, priority=10)

    @with_logging()
    async def run_highest_priority(self):
        parser_class = self.queue.pop_highest()
        if parser_class:
            parser_instance = parser_class(self.db, self.proxy)
            await parser_instance.run()

    @with_logging()
    async def run_lowest_priority(self):
        parser_class = self.queue.pop_lowest()
        if parser_class:
            parser_instance = parser_class(self.db, self.proxy)
            await parser_instance.run()
            
            self.emitter.emit("category_done", parser_instance.category_name)