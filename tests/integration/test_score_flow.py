import pytest
from django.test import Client

from apps.score.models import ScoreSubmission
from tests.conftest import score_data

pytestmark = pytest.mark.django_db


def test_intro_y_preguntas(client):
    assert client.get("/score/").status_code == 200
    r = client.get("/score/preguntas/")
    assert r.status_code == 200
    html = r.content.decode()
    assert html.count("data-question") == 22
    assert "No lo sé" in html


def test_envio_valido_redirige_al_resultado(submit_score):
    r = submit_score(D1="mala", B1="mala", C2="mala")
    assert r.status_code == 303
    s = ScoreSubmission.objects.get()
    assert r["Location"] == f"/score/resultado/{s.pk}/"
    assert s.questionnaire_version == "2026.1"
    assert s.profile == {"sector": "gestoria", "employees": "10-24"}
    assert [e["question_id"] for e in s.top_exposures] == ["D1", "C2", "B1"]
    assert s.partner is None


def test_resultado_muestra_datos_y_cabeceras(client, submit_score):
    r = client.get(submit_score(D1="mala")["Location"])
    assert r.status_code == 200
    html = r.content.decode()
    assert "Cambios de cuenta sin verificar" in html
    assert "Este resultado es orientativo" in html
    assert "Reservar llamada de 20 min" in html
    assert "utm_source=score&amp;utm_content=bajo" in html
    assert 'rel="noopener"' in html
    assert '<meta name="robots" content="noindex' in html
    assert "private" in r["Cache-Control"]
    assert "noindex" in r["X-Robots-Tag"]


def test_resultado_sin_exposiciones_muestra_buen_estado(client, submit_score):
    html = client.get(submit_score()["Location"]).content.decode()
    assert "No vemos puntos débiles destacables" in html


def test_envio_incompleto_devuelve_400(client):
    data = score_data()
    del data["q_A1"]
    r = client.post("/score/enviar/", data)
    assert r.status_code == 400
    assert "Elige una respuesta" in r.content.decode()
    assert ScoreSubmission.objects.count() == 0


def test_opcion_inventada_devuelve_400(client):
    r = client.post("/score/enviar/", score_data(A1="inventada"))
    assert r.status_code == 400
    assert ScoreSubmission.objects.count() == 0


def test_csrf_obligatorio():
    client = Client(enforce_csrf_checks=True)
    r = client.post("/score/enviar/", score_data())
    assert r.status_code == 403


def test_resultado_inexistente_404(client):
    assert client.get("/score/resultado/00000000-0000-0000-0000-000000000000/").status_code == 404


def test_get_en_enviar_no_permitido(client):
    assert client.get("/score/enviar/").status_code == 405
