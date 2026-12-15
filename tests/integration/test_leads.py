from unittest import mock

import pytest
from django.core import mail
from django.test import override_settings

from apps.leads import consents
from apps.leads.models import Consent, Lead, PartnerInquiry
from tests.conftest import lead_data

pytestmark = pytest.mark.django_db


@pytest.fixture
def result_url(client, submit_score):
    return submit_score(D1="mala")["Location"]


def post_lead(client, result_url, **overrides):
    return client.post(result_url + "lead/", lead_data(**overrides))


def test_lead_valido(client, result_url):
    r = post_lead(client, result_url, consent_marketing="on")
    assert r.status_code == 303
    assert r["Location"].endswith("?enviado=1#recibir")
    lead = Lead.objects.get()
    assert lead.email == "ana.garcia@ejemplo.es"
    assert lead.source == "score"
    assert (lead.sector, lead.employees) == ("gestoria", "10-24")
    html = client.get(r["Location"]).content.decode()
    assert "Resultado enviado a tu correo" in html


def test_consentimientos_guardados(client, result_url):
    post_lead(client, result_url)
    lead = Lead.objects.get()
    contact = lead.consents.get(purpose=Consent.Purpose.CONTACTO_RESULTADO)
    marketing = lead.consents.get(purpose=Consent.Purpose.COMUNICACIONES)
    assert contact.granted and contact.text_shown == consents.CONTACT_RESULT
    assert marketing.granted is False and marketing.text_shown == consents.MARKETING
    assert contact.policy_version == "2026-12"
    assert len(contact.ip_hash) == 64 and "127.0.0.1" not in contact.ip_hash


def test_sin_consentimiento_obligatorio_no_se_crea(client, result_url):
    r = post_lead(client, result_url, consent_contact=None)
    assert r.status_code == 400
    assert "Marca esta casilla" in r.content.decode()
    assert Lead.objects.count() == 0


def test_casillas_no_premarcadas(client, result_url):
    html = client.get(result_url).content.decode()
    assert "checked" not in html.split('id="recibir"')[1]


def test_correo_invalido(client, result_url):
    r = post_lead(client, result_url, email="no-es-un-correo")
    assert "nombre@empresa.es" in r.content.decode()
    assert Lead.objects.count() == 0


def test_honeypot_descarta(client, result_url):
    r = post_lead(client, result_url, website="http://spam.example")
    assert r.status_code == 302
    assert Lead.objects.count() == 0
    assert len(mail.outbox) == 0


@override_settings(FORM_MIN_SECONDS=3)
def test_envio_demasiado_rapido_descarta(client, result_url):
    post_lead(client, result_url)
    assert Lead.objects.count() == 0


def test_marca_de_tiempo_manipulada_descarta(client, result_url):
    post_lead(client, result_url, ts="falsa")
    assert Lead.objects.count() == 0


def test_limite_de_peticiones_devuelve_429(client, result_url):
    for _ in range(5):
        assert post_lead(client, result_url).status_code == 303
    r = post_lead(client, result_url)
    assert r.status_code == 429
    assert "demasiadas veces" in r.content.decode()


@override_settings(RATE_LIMITS={"form": (5, 600), "score": (2, 3600)})
def test_limite_de_scores(submit_score):
    assert submit_score().status_code == 303
    assert submit_score().status_code == 303
    assert submit_score().status_code == 429


def test_correos_enviados(client, result_url):
    post_lead(client, result_url)
    assert len(mail.outbox) == 2
    user, internal = mail.outbox
    assert user.subject == "Tu resultado del Score de CryptaGuard"
    assert user.to == ["ana.garcia@ejemplo.es"]
    assert "Cambios de cuenta sin verificar" in user.body
    assert result_url in user.body
    assert "calendly.com" in user.body
    assert user.alternatives[0][1] == "text/html"
    assert internal.to == ["equipo@example.com"]
    assert "Talleres Norte SL" in internal.body
    assert "/gestion/leads/lead/" in internal.body


def test_fallo_de_correo_no_pierde_el_lead(client, result_url, caplog):
    with mock.patch(
        "apps.leads.emails.EmailMultiAlternatives.send", side_effect=OSError("SMTP caído")
    ):
        r = post_lead(client, result_url)
    assert r.status_code == 303
    assert Lead.objects.count() == 1
    assert "ana.garcia@ejemplo.es" not in caplog.text
    assert "a***@e***.es" in caplog.text


def test_formulario_de_contacto(client):
    data = lead_data(message="Me gustaría saber más.")
    r = client.post("/contacto/", data)
    assert r.status_code == 303
    lead = Lead.objects.get()
    assert lead.source == "contacto" and lead.score is None
    assert lead.consents.get(purpose="contacto_resultado").text_shown == consents.CONTACT_REQUEST
    assert len(mail.outbox) == 1  # solo el aviso interno
    assert "Mensaje enviado" in client.get(r["Location"]).content.decode()


def test_solicitud_de_piloto(client):
    from apps.leads.antispam import make_token

    data = {
        "firm_name": "Asesoría Ejemplo",
        "contact_name": "Luis",
        "email": "luis@asesoria.es",
        "num_clients": "100-250",
        "consent_contact": "on",
        "ts": make_token(),
    }
    r = client.post("/despachos/", data)
    assert r.status_code == 303
    inquiry = PartnerInquiry.objects.get()
    assert inquiry.consents.get().purpose == "contacto_solicitud"
    assert mail.outbox[0].subject == "Solicitud de piloto: Asesoría Ejemplo"
    assert "Solicitud de piloto recibida" in client.get(r["Location"]).content.decode()


def test_solicitud_sin_consentimiento(client):
    from apps.leads.antispam import make_token

    data = {"firm_name": "X", "contact_name": "Y", "email": "a@b.es", "ts": make_token()}
    r = client.post("/despachos/", data)
    assert r.status_code == 400
    assert PartnerInquiry.objects.count() == 0
