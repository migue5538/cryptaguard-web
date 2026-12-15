from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403
from .base import env

DEBUG = False

# Obligatorias: si faltan, env() lanza ImproperlyConfigured y la app no arranca.
SECRET_KEY = env("SECRET_KEY")
DATABASES = {"default": env.db("DATABASE_URL")}
IP_HASH_SALT = env("IP_HASH_SALT")
EMAIL_HOST = env("EMAIL_HOST")
EMAIL_HOST_USER = env("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD")
ADMIN_URL = env("ADMIN_URL")
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS")

if len(SECRET_KEY) < 50:
    raise ImproperlyConfigured("SECRET_KEY debe tener al menos 50 caracteres.")
if len(IP_HASH_SALT) < 16:
    raise ImproperlyConfigured("IP_HASH_SALT debe tener al menos 16 caracteres.")
if ADMIN_URL.strip("/") in {"", "admin"}:
    raise ImproperlyConfigured("ADMIN_URL no puede ser /admin/ en producción.")

SECURE_SSL_REDIRECT = env.bool("SECURE_SSL_REDIRECT", default=True)
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
# Activar el preload solo cuando todos los subdominios sirvan HTTPS (ver README).
SECURE_HSTS_PRELOAD = env.bool("SECURE_HSTS_PRELOAD", default=True)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Detrás de un proxy que termina TLS (PaaS, nginx): confiar en X-Forwarded-Proto.
if TRUSTED_PROXY_COUNT > 0:  # noqa: F405
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

ADMIN_REQUIRE_2FA = True

# Valores que en desarrollo pueden quedarse en [TODO], pero no en producción.
for _name in ("DEFAULT_FROM_EMAIL", "NOTIFY_EMAIL", "SECURITY_CONTACT"):
    _value = globals()[_name]
    if not _value or "[TODO" in _value:
        raise ImproperlyConfigured(f"{_name} es obligatoria en producción.")
