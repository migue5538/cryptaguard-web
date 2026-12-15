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
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault("Permissions-Policy", settings.PERMISSIONS_POLICY)
        return response
