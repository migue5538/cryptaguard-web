import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "check_contrast", Path(__file__).resolve().parents[2] / "scripts" / "check_contrast.py"
)
check_contrast = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_contrast)


def test_paleta_cumple_aa():
    assert check_contrast.check() == []


def test_paleta_coincide_con_css():
    css = (Path(__file__).resolve().parents[2] / "static" / "css" / "site.css").read_text("utf-8")
    for key in ("marino", "accion", "bajo", "medio", "medio_texto", "alto", "borde_campo"):
        assert check_contrast.PALETTE[key].lower() in css
