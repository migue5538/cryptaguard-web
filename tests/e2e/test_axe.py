"""Accesibilidad automática con axe-core (local, sin CDN) en todas las páginas."""

import pytest

from tests.conftest import score_data

from .conftest import AXE

PATHS = [
    "/",
    "/score/",
    "/score/preguntas/",
    "/servicios/",
    "/despachos/",
    "/quienes-somos/",
    "/contacto/",
    "/incidente/",
    "/aviso-legal/",
    "/privacidad/",
    "/cookies/",
    "/no-existe/",
]
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]


def run_axe(page):
    # El contexto ignora la CSP solo para poder inyectar axe; la web no la relaja.
    page.add_script_tag(path=str(AXE))
    return page.evaluate(
        "tags => axe.run(document, {runOnly: {type: 'tag', values: tags}})"
        ".then(r => r.violations.map(v => ({id: v.id, impact: v.impact,"
        " nodes: v.nodes.map(n => n.target.join(' ')).slice(0, 5)})))",
        TAGS,
    )


@pytest.mark.parametrize("width", (1440, 390))
def test_axe_sin_violaciones(live_server, new_page, client, width):
    paths = [*PATHS, client.post("/score/enviar/", score_data(default="mala"))["Location"]]
    found = {}
    for path in paths:
        page = new_page(width, bypass_csp=True)
        page.goto(live_server.url + path, wait_until="networkidle")
        violations = run_axe(page)
        if violations:
            found[path] = violations
    assert found == {}


def test_axe_formulario_con_errores(live_server, new_page):
    page = new_page(bypass_csp=True)
    page.goto(live_server.url + "/contacto/", wait_until="networkidle")
    page.evaluate("document.querySelector('#formulario form').noValidate = true")
    page.get_by_role("button", name="Enviar mensaje").click()
    page.wait_for_load_state("networkidle")
    assert run_axe(page) == []
