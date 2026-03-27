import logging
from functools import wraps

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("app.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def with_logging(level=logging.INFO):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            logger = logging.getLogger(func.__module__)
            logger.log(level, f"Початок виконання: {func.__name__}")
            try:
                result = func(*args, **kwargs)
                logger.log(level, f"Успішне завершення: {func.__name__}")
                return result
            except Exception as e:
                logger.error(f"Помилка у {func.__name__}: {e}", exc_info=True)
                raise
        return wrapper
    return decorator