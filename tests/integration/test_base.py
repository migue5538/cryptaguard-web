import pytest
from django.db import IntegrityError

from apps.leads.models import Consent, Lead, Partner


@pytest.mark.django_db
def test_home_responde(client):
    assert client.get("/").status_code == 200


@pytest.mark.django_db
def test_consentimiento_necesita_un_solo_titular():
    with pytest.raises(IntegrityError):
        Consent.objects.create(
            purpose="contacto_resultado",
            granted=True,
            text_shown="x",
            policy_version="v",
            ip_hash="h",
        )


@pytest.mark.django_db
def test_partner_descartado_no_atribuible():
    p = Partner.objects.create(name="Gestoría X", code="gx", status=Partner.Status.DESCARTADO)
    assert not p.is_attributable
    lead = Lead.objects.create(name="A", company="B", email="a@b.es", source="contacto", partner=p)
    assert lead.partner == p
