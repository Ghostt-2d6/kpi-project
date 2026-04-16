from functools import wraps
from collections import OrderedDict
from typing import Callable, Any

def lru_memoize(maxsize: int = 128) -> Callable:
    """Декоратор для мемоїзації з логікою видалення LRU."""
    def decorator(func: Callable) -> Callable:
        cache: OrderedDict[str, Any] = OrderedDict()
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            key = str(args) + str(kwargs)
            
            if key in cache:
                cache.move_to_end(key)
                return cache[key]
            
            result = func(*args, **kwargs)
            cache[key] = result
            
            if len(cache) > maxsize:
                cache.popitem(last=False)
                
            return result
        return wrapper
    return decorator