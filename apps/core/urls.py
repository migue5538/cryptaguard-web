from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("servicios/", views.page("core/services.html", views.services_context), name="services"),
    path("despachos/", views.partners, name="partners"),
    path("quienes-somos/", views.page("core/about.html"), name="about"),
    path("contacto/", views.contact, name="contact"),
    path("incidente/", views.page("core/incident.html"), name="incident"),
    path("aviso-legal/", views.page("core/legal_notice.html"), name="legal_notice"),
    path("privacidad/", views.page("core/privacy.html"), name="privacy"),
    path("cookies/", views.page("core/cookies.html"), name="cookies"),
    path("estilo/", views.style_guide, name="style_guide"),
]
