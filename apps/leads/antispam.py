import time

from django.conf import settings
from django.core import signing

SALT = "cryptaguard.form-ts"
MAX_AGE = 60 * 60 * 24


def make_token():
    return signing.dumps(time.time(), salt=SALT)


def is_spam(data):
    """True si el envío debe descartarse: campo trampa relleno, marca ausente o envío demasiado
    rápido. Se descarta en silencio (el bot ve una confirmación normal)."""
    if data.get("website"):
        return True
    try:
        started = signing.loads(data.get("ts", ""), salt=SALT, max_age=MAX_AGE)
    except signing.BadSignature:
        return True
    return time.time() - float(started) < settings.FORM_MIN_SECONDS
