from .base_parser import BaseParser
from ..db.database import DatabaseManager
from ..utils.proxy import AuthProxy

class AccParser(BaseParser):
    def __init__(self, db: DatabaseManager, proxy: AuthProxy):
        super().__init__(db, proxy, "acc", 1658, 2, [])

class CaseParser(BaseParser):
    def __init__(self, db: DatabaseManager, proxy: AuthProxy):
        super().__init__(db, proxy, "case", 193, 40, ["Форм-фактор", "Установка плати", "Блок живлення", "Відсіків (всередині)", "Лицьова панель"])

class ClrParser(BaseParser):
    def __init__(self, db: DatabaseManager, proxy: AuthProxy):
        super().__init__(db, proxy, "clr", 303, 40, ["Тип", "TDP", "Вентилятор", "Висота", "Socket Intel", "Socket AMD"])

class CpuParser(BaseParser):
    def __init__(self, db: DatabaseManager, proxy: AuthProxy):
        super().__init__(db, proxy, "cpu", 186, 7, ["Socket", "TDP", "Хар-ки", "Частота", "Пам'ять ОЗП", "IGP"])

class GpuParser(BaseParser):
    def __init__(self, db: DatabaseManager, proxy: AuthProxy):
        super().__init__(db, proxy, "gpu", 189, 87, ["Пам'ять", "GPU", "Живлення", "Роз'єми"])

class HddParser(BaseParser):
    def __init__(self, db: DatabaseManager, proxy: AuthProxy):
        super().__init__(db, proxy, "hdd", 190, 9, ["Тип жорсткого диску", "Ємність", "Формат", "Оберти"])

class MbParser(BaseParser):
    def __init__(self, db: DatabaseManager, proxy: AuthProxy):
        super().__init__(db, proxy, "mb", 187, 62, ["Форм-фактор", "Socket", "Чипсет", "Слоти пам'яті", "Роз'єми", "Розширення"])

class OpticParser(BaseParser):
    def __init__(self, db: DatabaseManager, proxy: AuthProxy):
        super().__init__(db, proxy, "optic", 16, 7, ["Тип", "Підключення", "Механізм завантаження", "Носії"])

class OtherParser(BaseParser):
    def __init__(self, db: DatabaseManager, proxy: AuthProxy):
        super().__init__(db, proxy, "other", 194, 2, [])

class PciParser(BaseParser):
    def __init__(self, db: DatabaseManager, proxy: AuthProxy):
        super().__init__(db, proxy, "pci", 1207, 4, ["Тип", "RAID масив", "Підключення", "Додаткове живлення", "Виходи", "USB"])

class PsuParser(BaseParser):
    def __init__(self, db: DatabaseManager, proxy: AuthProxy):
        super().__init__(db, proxy, "psu", 351, 19, ["Потужність", "Форм-фактор", "Живлення", "Конекторів"])

class RamParser(BaseParser):
    def __init__(self, db: DatabaseManager, proxy: AuthProxy):
        super().__init__(db, proxy, "ram", 188, 40, ["Об'єм", "Тип", "Частота", "Схема таймінгів", "Напруга"])

class ScrdParser(BaseParser):
    def __init__(self, db: DatabaseManager, proxy: AuthProxy):
        super().__init__(db, proxy, "scrd", 192, 9, ["Призначення", "Каналів", "Підключення", "ЦАП", "АЦП"])

class SsdParser(BaseParser):
    def __init__(self, db: DatabaseManager, proxy: AuthProxy):
        super().__init__(db, proxy, "ssd", 61, 20, ["Ємність", "Формат", "NAND", "Запис", "Читання"])

class StrgParser(BaseParser):
    def __init__(self, db: DatabaseManager, proxy: AuthProxy):
        super().__init__(db, proxy, "strg", 938, 7, ["Тип", "Накопичувач", "Підключення"])

class TrmParser(BaseParser):
    def __init__(self, db: DatabaseManager, proxy: AuthProxy):
        super().__init__(db, proxy, "trm", 247, 17, [])