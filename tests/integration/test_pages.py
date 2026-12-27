import re
from html import unescape

import pytest

from apps.core.examples import SAMPLE_QUESTION, example_result
from scoring.questions import EXAMPLE_ANSWERS, get_questionnaire

pytestmark = pytest.mark.django_db

PAGES = [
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
]


@pytest.mark.parametrize("url", PAGES)
def test_paginas_200_con_un_h1(client, url):
    r = client.get(url)
    assert r.status_code == 200
    html = r.content.decode()
    assert len(re.findall(r"<h1[\s>]", html)) == 1
    assert '<html lang="es">' in html
    assert "<title>" in html and 'name="description"' in html
    assert 'href="#contenido"' in html


def test_titulos_unicos(client):
    titles = [
        re.search(r"<title>(.*?)</title>", client.get(u).content.decode()).group(1) for u in PAGES
    ]
    assert len(set(titles)) == len(titles)


def test_resultado_un_h1(client, submit_score):
    html = client.get(submit_score()["Location"]).content.decode()
    assert len(re.findall(r"<h1[\s>]", html)) == 1


def test_404_propia(client):
    r = client.get("/no-existe/")
    assert r.status_code == 404
    assert "No encontramos esta página" in r.content.decode()


def test_sin_scripts_ni_estilos_en_linea(client):
    for url in PAGES:
        html = client.get(url).content.decode()
        assert " style=" not in html, url
        assert "<style" not in html, url
        for tag in re.findall(r"<script[^>]*>", html):
            assert "src=" in tag or "nonce=" in tag, (url, tag)


def test_sin_recursos_de_terceros(client):
    for url in PAGES:
        html = client.get(url).content.decode()
        # Ningún recurso cargado (src, stylesheet, preload) desde otro dominio.
        assert not re.findall(r'src="https?://', html), url
        for tag in re.findall(r"<link[^>]*>", html):
            if 'rel="stylesheet"' in tag or 'rel="preload"' in tag or 'rel="icon"' in tag:
                assert 'href="/' in tag, (url, tag)
        assert "<iframe" not in html


def test_json_ld(client):
    home = client.get("/").content.decode()
    assert '"@type": "Organization"' in home
    services = client.get("/servicios/").content.decode()
    assert '"@type": "FAQPage"' in services
    assert services.count('type="application/ld+json" nonce="') == 3


def test_ejemplo_de_inicio(client):
    html = client.get("/").content.decode()
    assert "Ejemplo" in html and 'data-index="68"' in html
    assert "122.223" in html and "incibe.es" in html


def test_pregunta_de_muestra_en_inicio(client):
    """La pregunta de Inicio sale del cuestionario vigente y coincide con el ejemplo."""
    q = get_questionnaire().question(SAMPLE_QUESTION)
    text = unescape(client.get("/").content.decode())
    for expected in (q.text, q.exposure_title, q.why, q.action, *(o.text for o in q.options)):
        assert expected in text
    assert q.option(EXAMPLE_ANSWERS[SAMPLE_QUESTION]).factor > 0
    assert q.exposure_title in {e.title for e in example_result().top_exposures}


def test_robots(client):
    r = client.get("/robots.txt")
    body = r.content.decode()
    assert r["Content-Type"].startswith("text/plain")
    assert "Disallow: /score/resultado/" in body
    assert "gestion" not in body
    assert "Sitemap: http://testserver/sitemap.xml" in body


def test_sitemap(client):
    body = client.get("/sitemap.xml").content.decode()
    assert "/servicios/" in body and "/despachos/" in body
    assert "/score/resultado/" not in body


def test_security_txt(client):
    body = client.get("/.well-known/security.txt").content.decode()
    assert "Contact: " in body and "Expires: " in body
    assert "Preferred-Languages: es, en" in body
    assert "Canonical: http://testserver/.well-known/security.txt" in body


def test_admin_noindex(client):
    assert "noindex" in client.get("/gestion/login/")["X-Robots-Tag"]


def test_textos_prohibidos(client):
    prohibidos = ["NIS2", "60 %", "70 %", "líder", "vanguardia", "360", "→"]
    for url in PAGES:
        html = client.get(url).content.decode()
        for p in prohibidos:
            assert p not in html, (url, p)
