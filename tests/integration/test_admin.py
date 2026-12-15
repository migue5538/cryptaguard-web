import csv
import io

import pytest
from django.contrib.auth.models import User
from django.core.management import call_command

from apps.leads.models import Lead, Partner
from tests.conftest import lead_data

pytestmark = pytest.mark.django_db


@pytest.fixture
def staff_client(client):
    user = User.objects.create_superuser("admin", "admin@example.com", "x" * 20)
    client.force_login(user)
    return client


@pytest.mark.parametrize("url", ["/gestion/", "/gestion/leads/lead/", "/gestion/metricas/"])
def test_anonimo_redirigido(client, url):
    r = client.get(url)
    assert r.status_code == 302
    assert "/gestion/login/" in r["Location"]


def test_usuario_sin_staff_sin_acceso(client):
    user = User.objects.create_user("u", "u@example.com", "x" * 20)
    client.force_login(user)
    assert client.get("/gestion/leads/lead/").status_code == 302
    assert client.get("/gestion/metricas/").status_code == 302


def test_paginas_del_admin(staff_client, partner, submit_score):
    url = submit_score(p="demo")["Location"]
    staff_client.post(url + "lead/", lead_data())
    for page in [
        "/gestion/",
        "/gestion/leads/lead/",
        "/gestion/leads/partner/",
        "/gestion/score/scoresubmission/",
        "/gestion/leads/consent/",
        "/gestion/leads/partnerinquiry/",
        "/gestion/metricas/",
    ]:
        assert staff_client.get(page).status_code == 200, page
    html = staff_client.get("/gestion/leads/partner/").content.decode()
    assert "http://testserver/score/?p=demo" in html
    metrics = staff_client.get("/gestion/metricas/").content.decode()
    assert "Gestoría Demo" in metrics


def test_exportar_csv(staff_client, partner, submit_score):
    url = submit_score(p="demo", D1="mala")["Location"]
    staff_client.post(url + "lead/", lead_data(company="=HIPERVINCULO()"))
    lead = Lead.objects.get()
    r = staff_client.post(
        "/gestion/leads/lead/",
        {"action": "export_csv", "_selected_action": [lead.pk]},
    )
    assert r["Content-Type"].startswith("text/csv")
    rows = list(csv.reader(io.StringIO(r.content.decode("utf-8-sig")), delimiter=";"))
    assert rows[0][1] == "empresa"
    assert rows[1][1] == "'=HIPERVINCULO()"
    assert rows[1][3] == "ana.garcia@ejemplo.es"
    assert rows[1][9] == "Gestoría Demo"
    assert rows[1][11] == "Bajo"


def test_comando_create_partner(capsys):
    call_command("create_partner", "Gestoría Uno", "Gest-Uno", "--activo")
    p = Partner.objects.get()
    assert (p.code, p.status) == ("gest-uno", "piloto_activo")
    assert "/score/?p=gest-uno" in capsys.readouterr().out
