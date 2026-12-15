import logging

import pytest

from apps.leads.models import Lead, Partner
from apps.score.models import ScoreSubmission
from tests.conftest import lead_data, score_data

pytestmark = pytest.mark.django_db


def test_codigo_valido_se_propaga_al_formulario(client, partner):
    html = client.get("/score/preguntas/?p=demo&utm_source=gestoria").content.decode()
    assert 'name="p" value="demo"' in html
    assert 'name="utm_source" value="gestoria"' in html
    assert "Te lo recomienda: <strong>Gestoría Demo</strong>" in html


def test_score_y_lead_heredan_el_despacho(client, partner):
    data = score_data(p="demo", utm_source="gestoria", utm_campaign="piloto")
    r = client.post("/score/enviar/", data)
    s = ScoreSubmission.objects.get()
    assert s.partner == partner
    assert (s.utm_source, s.utm_campaign) == ("gestoria", "piloto")
    client.post(r["Location"] + "lead/", lead_data())
    lead = Lead.objects.get()
    assert lead.partner == partner
    assert lead.score == s


def test_codigo_inexistente_se_ignora_y_se_registra(client, caplog):
    with caplog.at_level(logging.INFO, logger="apps.core.attribution"):
        r = client.post("/score/enviar/", score_data(p="noexiste"))
    assert r.status_code == 303
    assert ScoreSubmission.objects.get().partner is None
    assert "noexiste" in caplog.text


def test_despacho_descartado_se_ignora(client, partner):
    partner.status = Partner.Status.DESCARTADO
    partner.save()
    client.post("/score/enviar/", score_data(p="demo"))
    assert ScoreSubmission.objects.get().partner is None


def test_recomendacion_solo_en_piloto_activo(client, partner):
    partner.status = Partner.Status.PROPUESTO
    partner.save()
    html = client.get("/score/?p=demo").content.decode()
    assert "Te lo recomienda" not in html
    assert 'href="/score/preguntas/?p=demo"' in html


def test_sin_cookies_de_atribucion(client, partner):
    r = client.get("/score/?p=demo")
    assert "sessionid" not in r.cookies


def test_contacto_atribuye_despacho(client, partner):
    from tests.conftest import lead_data as base

    data = base(message="Quiero información", p="demo")
    data["consent_contact"] = "on"
    client.post("/contacto/", data)
    lead = Lead.objects.get()
    assert (lead.source, lead.partner) == ("contacto", partner)
