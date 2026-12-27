from .base import *  # noqa: F403

DEBUG = False
SECRET_KEY = "test-secret-key"
IP_HASH_SALT = "test-sal"
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}
ADMIN_URL = "gestion/"
CALENDLY_URL = "https://calendly.com/ejemplo/20min"
NOTIFY_EMAIL = "equipo@example.com"
DEFAULT_FROM_EMAIL = "KryptaGuard <hola@example.com>"
SITE_URL = "http://testserver"
FORM_MIN_SECONDS = 0

WHITENOISE_USE_FINDERS = True
WHITENOISE_AUTOREFRESH = True

ADMIN_REQUIRE_2FA = False
