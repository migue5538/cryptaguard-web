"""Recorrido completo: despacho → Score con su enlace → resultado → lead → correos."""

from django.core import mail
from django.core.management import call_command

from apps.leads.models import Consent, Lead, Partner
from apps.score.models import ScoreSubmission
from scoring.questions import get_questionnaire

from .conftest import no_horizontal_overflow

Q = get_questionnaire()


def fill_lead(page):
    page.fill("#id_name", "Ana Prueba")
    page.fill("#id_company", "Prueba SL")
    page.fill("#id_email", "ana@example.com")
    page.check("#id_consent_contact")
    page.get_by_role("button", name="Recibir mi resultado por correo").click()
    page.wait_for_load_state("networkidle")


def assert_attributed(partner_code):
    score = ScoreSubmission.objects.get()
    lead = Lead.objects.get()
    assert score.partner.code == partner_code
    assert lead.partner.code == partner_code and lead.score == score
    assert lead.source == Lead.Source.SCORE
    assert lead.email == "ana@example.com"
    consents = {c.purpose: c.granted for c in Consent.objects.filter(lead=lead)}
    assert consents == {"contacto_resultado": True, "comunicaciones_comerciales": False}
    subjects = sorted(m.subject for m in mail.outbox)
    assert len(subjects) == 2
    assert any("Tu resultado" in s for s in subjects)
    assert any("Nuevo lead" in s and "Prueba SL" in s for s in subjects)
    return score


def test_recorrido_con_js(live_server, new_page):
    call_command("create_partner", "Gestoría Demo", "demo", "--activo")
    page = new_page(390)
    page.goto(live_server.url + "/?p=demo", wait_until="networkidle")
    page.get_by_role("link", name="Hacer el Score gratuito").first.click()
    assert "p=demo" in page.url
    assert page.get_by_text("Gestoría Demo").count() >= 1  # te lo recomienda tu despacho
    page.get_by_role("link", name="Empezar el Score").click()
    page.wait_for_load_state("networkidle")

    # Paso sin responder: avisa y no avanza.
    page.click("[data-next]")
    assert page.locator("[role=alert]:visible, .field-error:visible").count() >= 1
    assert page.locator("[data-prev]").is_hidden()

    total = 2 + len(Q.questions)
    for i in range(total):
        step = page.locator("[data-question]:visible")
        step.locator("input[type=radio]").nth(2 if i >= 2 else 0).check()
        if i < total - 1:
            page.click("[data-next]")
    page.get_by_role("button", name="Ver mi resultado").click()
    page.wait_for_url("**/score/resultado/**")
    page.wait_for_load_state("networkidle")

    assert page.locator("h1").count() == 1
    # La animación del índice termina en el valor real.
    page.wait_for_function(
        "() => { const el = document.querySelector('[data-count-to]');"
        " return el.textContent.trim() === el.dataset.countTo; }"
    )
    assert no_horizontal_overflow(page)
    fill_lead(page)
    assert page.locator("#confirmacion").is_visible()

    score = assert_attributed("demo")
    assert score.level == "alto"
    assert page.console_errors == []
    assert Partner.objects.get(code="demo").scores.count() == 1


def test_recorrido_sin_js(live_server, new_page, partner):
    page = new_page(1440, java_script_enabled=False)
    page.goto(live_server.url + "/score/?p=demo")
    page.get_by_role("link", name="Empezar el Score").click()
    # Sin JS se ve el formulario largo entero.
    assert page.locator("[data-question]:visible").count() == 2 + len(Q.questions)
    page.check('input[name="sector"][value="gestoria"]')
    page.check('input[name="employees"][value="10-24"]')
    for q in Q.questions:
        page.check(f'input[name="q_{q.id}"][value="parcial"]')
    page.get_by_role("button", name="Ver mi resultado").click()
    page.wait_for_url("**/score/resultado/**")
    assert "Medio" in page.locator("main").inner_text()
    fill_lead(page)
    assert "enviado=1" in page.url
    assert page.locator("#confirmacion").count() == 1
    assert assert_attributed("demo").level == "medio"
