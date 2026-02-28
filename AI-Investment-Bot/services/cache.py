import time

_cache = {}
_CACHE_TTL = 60 * 15  

def get_cache(key):
    data = _cache.get(key)
    if not data:
        return None

    value, timestamp = data
    if time.time() - timestamp > _CACHE_TTL:
        del _cache[key]
        return None

    return value

def set_cache(key, value):
    _cache[key] = (value, time.time())
