from .base import *  # noqa: F403
from .base import env

DEBUG = True
# Si .env deja estas variables vacías (como en .env.example), se usan valores de desarrollo.
SECRET_KEY = env("SECRET_KEY", default="") or "dev-inseguro-no-usar-en-produccion"
IP_HASH_SALT = env("IP_HASH_SALT", default="") or "dev-sal"
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

WHITENOISE_USE_FINDERS = True
WHITENOISE_AUTOREFRESH = True

# En local se puede entrar sin 2FA; ponlo a True para probarlo.
ADMIN_REQUIRE_2FA = env.bool("ADMIN_REQUIRE_2FA", default=False)
