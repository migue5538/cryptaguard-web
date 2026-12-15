import hashlib
import hmac

from django.conf import settings


def client_ip(request):
    """IP del cliente. Con N proxies de confianza, se toma la entrada N-ésima desde el final."""
    count = settings.TRUSTED_PROXY_COUNT
    if count > 0:
        forwarded = [p.strip() for p in request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")]
        forwarded = [p for p in forwarded if p]
        if len(forwarded) >= count:
            return forwarded[-count]
    return request.META.get("REMOTE_ADDR", "")


def ip_hash(request):
    key = settings.IP_HASH_SALT.encode()
    return hmac.new(key, client_ip(request).encode(), hashlib.sha256).hexdigest()


def user_agent(request):
    return request.META.get("HTTP_USER_AGENT", "")[:255]


def mask_email(email):
    """ana.garcia@empresa.es → a***@e***.es (para logs)."""
    if not email or "@" not in email:
        return "***"
    local, _, domain = email.partition("@")
    name, dot, tld = domain.rpartition(".")
    if not dot:
        name, tld = domain, ""
    return f"{local[:1]}***@{name[:1]}***{dot}{tld}"
