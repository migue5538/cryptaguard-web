from .base import *  # noqa: F403
from .base import env

DEBUG = True
SECRET_KEY = env("SECRET_KEY", default="dev-inseguro-no-usar-en-produccion")
IP_HASH_SALT = env("IP_HASH_SALT", default="dev-sal")
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
SHOW_LEGAL_DRAFT_NOTICE = True

WHITENOISE_USE_FINDERS = True
WHITENOISE_AUTOREFRESH = True

# En local se puede entrar sin 2FA; ponlo a True para probarlo.
ADMIN_REQUIRE_2FA = env.bool("ADMIN_REQUIRE_2FA", default=False)
