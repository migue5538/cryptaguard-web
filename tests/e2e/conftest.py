"""Pruebas de extremo a extremo con Playwright contra el live_server de pytest-django.

Ejecutar: python -m pytest -m e2e tests/e2e   (o make e2e / .\\tasks.ps1 e2e)
"""

import os
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SCREENSHOTS = ROOT / "docs" / "screenshots"
AXE = Path(__file__).parent / "vendor" / "axe.min.js"
WIDTHS = (1440, 390)


def pytest_collection_modifyitems(items):
    for item in items:
        if "tests/e2e" in item.nodeid.replace("\\", "/"):
            item.add_marker(pytest.mark.e2e)
            item.add_marker(pytest.mark.django_db(transaction=True))


@pytest.fixture(scope="session")
def browser():
    # Playwright síncrono corre su propio bucle de eventos y Django lo toma por contexto
    # async. Solo se permite durante las pruebas e2e, nunca en el resto de la suite.
    os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()
    os.environ.pop("DJANGO_ALLOW_ASYNC_UNSAFE", None)


@pytest.fixture
def new_page(browser):
    contexts = []

    def _new(width=1440, **kwargs):
        ctx = browser.new_context(
            viewport={"width": width, "height": 900}, locale="es-ES", **kwargs
        )
        contexts.append(ctx)
        page = ctx.new_page()
        page.console_errors = []
        page.on(
            "console",
            lambda m: page.console_errors.append(m.text) if m.type == "error" else None,
        )
        page.on("pageerror", lambda e: page.console_errors.append(str(e)))
        return page

    yield _new
    for ctx in contexts:
        ctx.close()


def no_horizontal_overflow(page):
    return page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
