import os
import subprocess
import sys
from datetime import timedelta
from pathlib import Path

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import override_settings
from django.utils import timezone
from django_otp.oath import TOTP
from django_otp.plugins.otp_totp.models import TOTPDevice

from apps.leads.models import Consent, Lead, PartnerInquiry
from apps.score.models import ScoreSubmission
from tests.conftest import lead_data

pytestmark = pytest.mark.django_db
ROOT = Path(__file__).resolve().parents[2]


# ---------- Cabeceras ----------


def test_cabeceras_de_seguridad(client):
    r = client.get("/")
    csp = r["Content-Security-Policy"]
    assert "default-src 'self'" in csp
    assert "script-src 'self' 'nonce-" in csp
    assert "object-src 'none'" in csp and "frame-ancestors 'none'" in csp
    assert "unsafe-inline" not in csp and "unsafe-eval" not in csp
    assert r["X-Frame-Options"] == "DENY"
    assert r["X-Content-Type-Options"] == "nosniff"
    assert r["Referrer-Policy"] == "strict-origin-when-cross-origin"
    assert r["Cross-Origin-Opener-Policy"] == "same-origin"
    assert "camera=()" in r["Permissions-Policy"]


def test_nonce_distinto_en_cada_respuesta(client):
    def nonce(r):
        return r["Content-Security-Policy"].split("'nonce-")[1].split("'")[0]

    assert nonce(client.get("/")) != nonce(client.get("/"))


def test_admin_solo_relaja_estilos(admin_client):
    csp = admin_client.get("/gestion/")["Content-Security-Policy"]
    assert "style-src 'self' 'unsafe-inline'" in csp
    script_src = csp.split("script-src")[1].split(";")[0]
    assert "unsafe-inline" not in script_src


# ---------- Producción ----------

PROD_ENV = {
    "DJANGO_SETTINGS_MODULE": "config.settings.prod",
    "SECRET_KEY": "x" * 30 + "-k9$Qz!pL2@vB7#nM4^tR8&wY1*eU5(i",
    "DATABASE_URL": "sqlite:///:memory:",
    "IP_HASH_SALT": "s" * 32,
    "EMAIL_HOST": "smtp.example.com",
    "EMAIL_HOST_USER": "u",
    "EMAIL_HOST_PASSWORD": "p",
    "ADMIN_URL": "gestion-interna/",
    "ALLOWED_HOSTS": "cryptaguard.example",
    "SITE_URL": "https://cryptaguard.example",
    "DEFAULT_FROM_EMAIL": "CryptaGuard <hola@cryptaguard.example>",
    "NOTIFY_EMAIL": "equipo@cryptaguard.example",
    "SECURITY_CONTACT": "mailto:seguridad@cryptaguard.example",
}


def run_manage(*args, **env):
    skip = {*PROD_ENV, "DJANGO_ALLOW_ASYNC_UNSAFE"}
    full_env = {k: v for k, v in os.environ.items() if k not in skip}
    full_env.update(env)
    return subprocess.run(  # noqa: S603 (comando fijo)
        [sys.executable, "manage.py", *args],
        cwd=ROOT,
        env=full_env,
        capture_output=True,
        text=True,
        timeout=120,
    )


def test_check_deploy_sin_avisos():
    r = run_manage("check", "--deploy", "--fail-level", "WARNING", **PROD_ENV)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "no issues" in r.stdout


@pytest.mark.parametrize(
    "override",
    [
        {"SECRET_KEY": ""},
        {"ADMIN_URL": "admin/"},
        {"IP_HASH_SALT": "corta"},
        {"NOTIFY_EMAIL": "[TODO]"},
        {"SECURITY_CONTACT": ""},
    ],
)
def test_prod_no_arranca_mal_configurado(override):
    env = {**PROD_ENV, **override}
    env = {k: v for k, v in env.items() if v}
    r = run_manage("check", **env)
    assert r.returncode != 0
    assert "ImproperlyConfigured" in r.stderr


PROD_HEADERS_SCRIPT = """
import json
from django.conf import settings
from django.test import Client, override_settings
# Sin collectstatic previo no hay manifiesto: se sirve con el almacenamiento simple.
simple = {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}
with override_settings(STORAGES={**settings.STORAGES, "staticfiles": simple}):
    r = Client().get("/aviso-legal/", secure=True, HTTP_HOST="cryptaguard.example")
print(json.dumps({"status": r.status_code, **{k: v for k, v in r.headers.items()}}))
"""


def test_cabeceras_en_produccion():
    r = run_manage("shell", "-c", PROD_HEADERS_SCRIPT, **PROD_ENV)
    assert r.returncode == 0, r.stderr
    import json

    h = json.loads(r.stdout.strip().splitlines()[-1])
    assert h["status"] == 200
    assert h["Strict-Transport-Security"] == "max-age=31536000; includeSubDomains; preload"
    assert "default-src 'self'" in h["Content-Security-Policy"]
    assert h["X-Frame-Options"] == "DENY"
    assert h["X-Content-Type-Options"] == "nosniff"
    assert h["Referrer-Policy"] == "strict-origin-when-cross-origin"
    assert "camera=()" in h["Permissions-Policy"]


def test_produccion_redirige_a_https():
    script = (
        "from django.test import Client;"
        "r = Client().get('/', HTTP_HOST='cryptaguard.example');"
        "print(r.status_code, r['Location'])"
    )
    r = run_manage("shell", "-c", script, **{**PROD_ENV, "SECURE_SSL_REDIRECT": "True"})
    assert r.stdout.split()[-2:] == ["301", "https://cryptaguard.example/"], r.stderr


# ---------- 2FA del admin ----------


@pytest.fixture
def staff_user(db):
    return get_user_model().objects.create_user(
        "equipo",
        "equipo@example.com",
        "clave-larga-de-prueba-123",
        is_staff=True,
        is_superuser=True,
    )


@override_settings(ADMIN_REQUIRE_2FA=True)
def test_2fa_sin_verificar_no_entra(client, staff_user):
    client.force_login(staff_user)
    assert client.get("/gestion/").status_code == 302
    assert client.get("/gestion/metricas/").status_code == 302


@override_settings(ADMIN_REQUIRE_2FA=True)
def test_2fa_login_pide_codigo(client, staff_user):
    TOTPDevice.objects.create(user=staff_user, name="app")
    assert "django_otp/css/login.css" in client.get("/gestion/login/").content.decode()
    # Con usuario y contraseña correctos pero sin código, no entra y pide el código.
    r = client.post(
        "/gestion/login/", {"username": "equipo", "password": "clave-larga-de-prueba-123"}
    )
    assert 'name="otp_token"' in r.content.decode()
    assert client.get("/gestion/").status_code == 302


@override_settings(ADMIN_REQUIRE_2FA=True)
def test_2fa_login_con_codigo(client, staff_user):
    device = TOTPDevice.objects.create(user=staff_user, name="app")
    totp = TOTP(device.bin_key, device.step, device.t0, device.digits, device.drift)
    r = client.post(
        "/gestion/login/",
        {
            "username": "equipo",
            "password": "clave-larga-de-prueba-123",
            "otp_device": device.persistent_id,
            "otp_token": f"{totp.token():06d}",
            "next": "/gestion/",
        },
    )
    assert r.status_code == 302
    assert client.get("/gestion/").status_code == 200
    assert client.get("/gestion/metricas/").status_code == 200


@override_settings(ADMIN_REQUIRE_2FA=True)
def test_2fa_codigo_incorrecto(client, staff_user):
    device = TOTPDevice.objects.create(user=staff_user, name="app")
    r = client.post(
        "/gestion/login/",
        {
            "username": "equipo",
            "password": "clave-larga-de-prueba-123",
            "otp_device": device.persistent_id,
            "otp_token": "000000",
        },
    )
    assert r.status_code == 200
    assert client.get("/gestion/").status_code == 302


def test_comando_setup_2fa(staff_user, capsys):
    call_command("setup_2fa", "equipo")
    out = capsys.readouterr().out
    assert "otpauth://totp/" in out
    assert TOTPDevice.objects.filter(user=staff_user).count() == 1


# ---------- Conservación y supresión ----------


def _age(obj, days, field="created_at"):
    type(obj).objects.filter(pk=obj.pk).update(**{field: timezone.now() - timedelta(days=days)})


def _lead(client, submit_score, **overrides):
    url = submit_score()["Location"]
    client.post(url + "lead/", lead_data(**overrides))
    return Lead.objects.latest("created_at")


def test_purge_data(client, submit_score, settings):
    settings.SCORE_RETENTION_DAYS = 180
    settings.RETENTION_DAYS = 730
    viejo = ScoreSubmission.objects.get(pk=submit_score()["Location"].split("/")[-2])
    reciente = ScoreSubmission.objects.get(pk=submit_score()["Location"].split("/")[-2])
    _age(viejo, 200)

    lead_viejo = _lead(client, submit_score)
    cliente = _lead(client, submit_score, email="cliente@ejemplo.es")
    Lead.objects.filter(pk=cliente.pk).update(status=Lead.Status.CLIENTE)
    for lead in (lead_viejo, cliente):
        _age(lead, 800, "updated_at")
        _age(lead.score, 800)
    inquiry = PartnerInquiry.objects.create(
        firm_name="D", contact_name="C", email="d@ejemplo.es", num_clients="<100"
    )
    _age(inquiry, 800)

    call_command("purge_data", "--dry-run")
    assert ScoreSubmission.objects.filter(pk=viejo.pk).exists()

    call_command("purge_data")
    assert not ScoreSubmission.objects.filter(pk=viejo.pk).exists()
    assert ScoreSubmission.objects.filter(pk=reciente.pk).exists()
    lead_viejo.refresh_from_db()
    assert lead_viejo.email.endswith("@anonimizado.invalid")
    assert lead_viejo.name == "Anonimizado" and lead_viejo.phone == ""
    assert lead_viejo.score is not None  # se conserva para estadística
    assert set(lead_viejo.consents.values_list("ip_hash", flat=True)) == {""}
    cliente.refresh_from_db()
    assert cliente.email == "cliente@ejemplo.es"
    assert not PartnerInquiry.objects.filter(pk=inquiry.pk).exists()


def test_delete_lead(client, submit_score, capsys):
    lead = _lead(client, submit_score)
    score_id = lead.score_id
    call_command("delete_lead", "ana.garcia@ejemplo.es")
    assert Lead.objects.filter(pk=lead.pk).exists()
    out = capsys.readouterr().out
    assert "ana.garcia" not in out and "a***@e***.es" in out

    call_command("delete_lead", "ANA.GARCIA@ejemplo.es", "--yes")
    assert not Lead.objects.filter(pk=lead.pk).exists()
    assert not Consent.objects.filter(lead_id=lead.pk).exists()
    assert ScoreSubmission.objects.filter(pk=score_id).exists()


# ---------- Logs ----------


def test_logs_sin_correo_en_claro(client, submit_score, caplog):
    caplog.set_level("INFO")
    _lead(client, submit_score)
    assert "ana.garcia@ejemplo.es" not in caplog.text.lower()
    assert "a***@e***.es" in caplog.text
