"""Comprueba el contraste WCAG de los pares de color de la paleta.

Uso: python scripts/check_contrast.py   (sale con código 1 si algún par no cumple)
"""

import sys

PALETTE = {
    "marino": "#0D2B45",
    "marino_medio": "#1F4E79",
    "texto": "#1A2733",
    "texto_sec": "#4A5A6A",
    "fondo": "#FFFFFF",
    "fondo_alt": "#F2F5F8",
    "borde": "#D5DDE5",
    "accion": "#0B7A75",
    "accion_hover": "#086360",
    "bajo": "#2E7D4F",
    "medio": "#B7791F",
    "medio_texto": "#8A5A12",
    "alto": "#B42318",
    "pie_texto": "#C9D6E2",
    "borde_campo": "#76879A",
}

# (texto, fondo, mínimo). 4,5 texto normal; 3 texto grande y elementos gráficos.
PAIRS = [
    ("texto", "fondo", 4.5),
    ("texto", "fondo_alt", 4.5),
    ("texto_sec", "fondo", 4.5),
    ("texto_sec", "fondo_alt", 4.5),
    ("marino", "fondo", 4.5),
    ("marino", "fondo_alt", 4.5),
    ("marino_medio", "fondo", 4.5),
    ("marino_medio", "fondo_alt", 4.5),
    ("fondo", "accion", 4.5),
    ("fondo", "accion_hover", 4.5),
    ("fondo", "marino", 4.5),
    ("pie_texto", "marino", 4.5),
    ("bajo", "fondo", 4.5),
    ("bajo", "fondo_alt", 4.5),
    ("medio_texto", "fondo", 4.5),
    ("medio_texto", "fondo_alt", 4.5),
    ("alto", "fondo", 4.5),
    ("alto", "fondo_alt", 4.5),
    ("fondo", "bajo", 4.5),
    ("fondo", "medio_texto", 4.5),
    ("fondo", "alto", 4.5),
    # Gráficos (barras, medidor, anillo de foco): 3:1 sobre su fondo.
    ("medio", "fondo", 3.0),
    ("medio", "fondo_alt", 3.0),
    ("accion", "fondo", 3.0),
    ("accion", "fondo_alt", 3.0),
    ("borde_campo", "fondo", 3.0),
    ("borde_campo", "fondo_alt", 3.0),
    ("fondo", "marino", 3.0),  # anillo de foco blanco en el pie
]


def _channel(c):
    c = c / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_color):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def ratio(fg, bg):
    a, b = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def check():
    failures = []
    for fg, bg, minimum in PAIRS:
        r = ratio(PALETTE[fg], PALETTE[bg])
        ok = r >= minimum
        print(f"{'OK ' if ok else 'MAL'} {fg:>12} sobre {bg:<12} {r:5.2f} (mín. {minimum})")
        if not ok:
            failures.append((fg, bg, r))
    return failures


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(1 if check() else 0)
