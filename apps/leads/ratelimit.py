import time

from django.conf import settings
from django.core.cache import cache

from .security import ip_hash


def is_limited(request, scope):
    """Cuenta una petición y devuelve True si se supera el límite de la ventana fija."""
    limit, window = settings.RATE_LIMITS[scope]
    bucket = int(time.time() // window)
    key = f"rl:{scope}:{ip_hash(request)[:32]}:{bucket}"
    if cache.add(key, 1, timeout=window):
        return False
    try:
        count = cache.incr(key)
    except ValueError:
        cache.set(key, 1, timeout=window)
        return False
    return count > limit
