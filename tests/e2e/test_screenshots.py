"""Capturas de todas las páginas a 1440 y 390 px en docs/screenshots/ (sección 13)."""

import pytest

from tests.conftest import score_data

from .conftest import SCREENSHOTS, WIDTHS, no_horizontal_overflow

PAGES = {
    "inicio": "/",
    "score-presentacion": "/score/?p=demo",
    "servicios": "/servicios/",
    "despachos": "/despachos/",
    "quienes-somos": "/quienes-somos/",
    "contacto": "/contacto/",
    "incidente": "/incidente/",
    "aviso-legal": "/aviso-legal/",
    "privacidad": "/privacidad/",
    "cookies": "/cookies/",
    "404": "/no-existe/",
}


@pytest.fixture
def results(client):
    urls = {}
    for name, answer in (("bajo", "buena"), ("medio", "parcial"), ("alto", "mala")):
        urls[name] = client.post("/score/enviar/", score_data(default=answer))["Location"]
    return urls


@pytest.mark.parametrize("width", WIDTHS)
def test_capturas(live_server, new_page, results, partner, width):
    pages = dict(PAGES)
    pages.update({f"score-resultado-{k}": v for k, v in results.items()})
    pages["score-preguntas"] = "/score/preguntas/"
    for name, path in pages.items():
        # Sin animaciones para que las capturas muestren el estado final (índice y barras).
        page = new_page(width, reduced_motion="reduce")
        page.goto(live_server.url + path, wait_until="networkidle")
        page.screenshot(path=str(SCREENSHOTS / f"{name}-{width}.png"), full_page=True)
        assert no_horizontal_overflow(page), f"{name} desborda en horizontal a {width}px"
        if name.startswith("score-resultado-"):
            shown = page.locator("[data-count-to]").inner_text().strip()
            assert shown == page.locator("[data-count-to]").get_attribute("data-count-to")
        # La propia 404 aparece en la consola como recurso no encontrado: es lo esperado.
        errors = [e for e in page.console_errors if not (name == "404" and "404" in e)]
        assert errors == [], (name, errors)
