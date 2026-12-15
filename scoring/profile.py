"""Preguntas de perfil (no puntuables). Sin dependencias de Django."""

SECTOR_CHOICES = [
    ("gestoria", "Gestoría o asesoría"),
    ("juridico", "Despacho jurídico"),
    ("salud", "Clínica o salud"),
    ("industria", "Industria"),
    ("comercio", "Comercio"),
    ("servicios", "Servicios profesionales"),
    ("otro", "Otro"),
]

EMPLOYEE_CHOICES = [
    ("1-9", "1–9"),
    ("10-24", "10–24"),
    ("25-49", "25–49"),
    ("50-100", "50–100"),
    ("100+", "Más de 100"),
]

NUM_CLIENTS_CHOICES = [
    ("<100", "Menos de 100"),
    ("100-250", "100–250"),
    ("250-500", "250–500"),
    (">500", "Más de 500"),
]
