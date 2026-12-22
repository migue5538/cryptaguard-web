"""Genera static/img/og.png (1200×630) y static/img/apple-touch-icon.png (180×180).

Uso: python scripts/build_brand_assets.py   (requiere Playwright con Chromium)
"""

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
FONTS = (ROOT / "static" / "fonts").as_uri()
MARK = """<svg viewBox="0 0 32 20" width="{w}" aria-hidden="true"><g fill="none" stroke="{c}"
stroke-width="3.2"><path d="M4 17A12 12 0 0 1 9.29 7.05"/><path d="M10.74 6.21A12 12 0 0 1
21.26 6.21"/><path d="M22.71 7.05A12 12 0 0 1 28 17"/></g><path d="M16 17 19.4 9.2"
stroke="{n}" stroke-width="2.2" stroke-linecap="round"/><circle cx="16" cy="17" r="2.2"
fill="{c}"/></svg>"""

FONT_CSS = f"""
@font-face {{ font-family: Archivo; src: url({FONTS}/archivo-latin-wght.woff2);
  font-weight: 100 900; }}
@font-face {{ font-family: Plex; src: url({FONTS}/ibm-plex-sans-latin-400-normal.woff2); }}
* {{ margin: 0; box-sizing: border-box; }}
"""

OG = f"""<!doctype html><html><head><style>{FONT_CSS}
body {{ width: 1200px; height: 630px; background: #0D2B45; color: #fff; padding: 72px 80px;
  display: flex; flex-direction: column; justify-content: space-between; font-family: Plex; }}
.brand {{ display: flex; align-items: center; gap: 18px; font: 700 44px Archivo;
  letter-spacing: -0.02em; }}
h1 {{ font: 650 64px/1.1 Archivo; letter-spacing: -0.02em; max-width: 960px; }}
p {{ font-size: 28px; color: #C9D6E2; }}
</style></head><body>
<div class="brand">{MARK.format(w=72, c="#fff", n="#5FD3CC")}KryptaGuard</div>
<h1>Descubre cuánto riesgo digital tiene tu empresa en 15 minutos</h1>
<p>Score gratuito para pymes. Qué corregir antes de que un incidente te cueste dinero.</p>
</body></html>"""

ICON = f"""<!doctype html><html><head><style>{FONT_CSS}
body {{ width: 180px; height: 180px; background: #0D2B45; display: grid; place-items: center; }}
</style></head><body>{MARK.format(w=128, c="#fff", n="#5FD3CC")}</body></html>"""


def main():
    out = ROOT / "static" / "img"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for html, name, size in [
            (OG, "og.png", (1200, 630)),
            (ICON, "apple-touch-icon.png", (180, 180)),
        ]:
            page = browser.new_page(viewport={"width": size[0], "height": size[1]})
            tmp = ROOT / "tools" / f"_{name}.html"
            tmp.parent.mkdir(exist_ok=True)
            tmp.write_text(html, encoding="utf-8")
            page.goto(tmp.as_uri(), wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            tmp.unlink()
            page.screenshot(path=str(out / name))
            print("Generado", out / name)
        browser.close()


if __name__ == "__main__":
    main()
