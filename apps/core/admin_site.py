"""Sitio de administración con segundo factor (TOTP) obligatorio si ADMIN_REQUIRE_2FA.

Se decide en cada petición para que los tests puedan activarlo con override_settings.
"""

from functools import wraps

from django.conf import settings
from django.contrib.admin import AdminSite
from django.contrib.auth.views import redirect_to_login
from django.urls import reverse
from django_otp.admin import OTPAdminSite


class KryptaGuardAdminSite(OTPAdminSite):
    def has_permission(self, request):
        if settings.ADMIN_REQUIRE_2FA:
            return super().has_permission(request)
        return AdminSite.has_permission(self, request)

    def login(self, request, extra_context=None):
        if settings.ADMIN_REQUIRE_2FA:
            self.login_form = OTPAdminSite.login_form
            self.login_template = OTPAdminSite.login_template
        else:
            self.login_form = None
            self.login_template = None
        return super().login(request, extra_context)


def admin_required(view):
    """Igual que staff_member_required, pero con las mismas reglas (2FA) que el admin."""
    from django.contrib import admin

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if admin.site.has_permission(request):
            return view(request, *args, **kwargs)
        return redirect_to_login(request.get_full_path(), reverse("admin:login"))

    return wrapper
