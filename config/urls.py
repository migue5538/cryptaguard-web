from django.conf import settings
from django.contrib import admin
from django.urls import include, path

from apps.leads.admin_metrics import metrics

urlpatterns = [
    path(f"{settings.ADMIN_URL}metricas/", metrics, name="cg_metrics"),
    path(settings.ADMIN_URL, admin.site.urls),
    path("score/", include("apps.score.urls")),
    path("", include("apps.core.urls")),
]
