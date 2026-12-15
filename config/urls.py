from django.conf import settings
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from apps.core.admin_site import CryptaGuardAdminSite
from apps.core.sitemaps import StaticSitemap
from apps.core.technical import robots_txt, security_txt
from apps.leads.admin_metrics import metrics

# Mismo objeto admin.site (los ModelAdmin ya están registrados), con la clase que exige 2FA.
admin.site.__class__ = CryptaGuardAdminSite

urlpatterns = [
    path(f"{settings.ADMIN_URL}metricas/", metrics, name="cg_metrics"),
    path(settings.ADMIN_URL, admin.site.urls),
    path("robots.txt", robots_txt),
    path(".well-known/security.txt", security_txt),
    path("sitemap.xml", sitemap, {"sitemaps": {"paginas": StaticSitemap}}, name="sitemap"),
    path("score/", include("apps.score.urls")),
    path("", include("apps.core.urls")),
]
