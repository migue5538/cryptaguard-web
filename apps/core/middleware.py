from django.conf import settings
from django.utils.functional import SimpleLazyObject

from .attribution import UTM_KEYS, Attribution, resolve

_KEYS = ("p", *UTM_KEYS)


class AttributionMiddleware:
    """Expone request.attribution a partir de ?p= / utm_* (GET) o de campos ocultos (POST)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        source = request.POST if request.method == "POST" else request.GET
        if any(k in source for k in _KEYS):
            request.attribution = SimpleLazyObject(lambda: resolve(source))
        else:
            request.attribution = Attribution()
        return self.get_response(request)


class SecurityHeadersMiddleware:
    """Permissions-Policy en todas las respuestas. En el admin de Django (que usa algunos
    estilos en línea) se permite 'unsafe-inline' solo en style-src; la web pública no."""

    def __init__(self, get_response):
        self.get_response = get_response
        self.admin_prefix = "/" + settings.ADMIN_URL.lstrip("/")

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault("Permissions-Policy", settings.PERMISSIONS_POLICY)
        if request.path.startswith(self.admin_prefix):
            response._csp_update = {"style-src": ["'unsafe-inline'"]}
            response.setdefault("X-Robots-Tag", "noindex, nofollow")
        return response
