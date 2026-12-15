from django.urls import path

from . import views

app_name = "score"

urlpatterns = [
    path("", views.intro, name="intro"),
    path("preguntas/", views.questions, name="questions"),
    path("enviar/", views.submit, name="submit"),
    path("resultado/<uuid:pk>/", views.result, name="result"),
    path("resultado/<uuid:pk>/lead/", views.lead, name="lead"),
]
