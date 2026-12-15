"""Cálculo del Score. Funciones puras, deterministas y sin Django."""

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from .questions import Questionnaire

LEVEL_BAJO = "bajo"
LEVEL_MEDIO = "medio"
LEVEL_ALTO = "alto"
MAX_EXPOSURES = 3


class InvalidAnswers(ValueError):
    pass


@dataclass(frozen=True)
class Exposure:
    question_id: str
    area: str
    title: str
    why: str
    action: str

    def as_dict(self):
        return {
            "question_id": self.question_id,
            "area": self.area,
            "title": self.title,
            "why": self.why,
            "action": self.action,
        }


@dataclass(frozen=True)
class Result:
    risk_index: int
    level: str
    area_scores: dict
    top_exposures: tuple[Exposure, ...]


def level_for(index):
    if index <= 34:
        return LEVEL_BAJO
    if index <= 64:
        return LEVEL_MEDIO
    return LEVEL_ALTO


def _index(pairs):
    """pairs: [(peso, factor)] → round(100 × Σ(peso × factor) / Σ(peso)), redondeo half-up."""
    total_weight = sum(w for w, _ in pairs)
    weighted = sum(Decimal(w) * f for w, f in pairs)
    value = Decimal(100) * weighted / Decimal(total_weight)
    return int(value.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def validate(questionnaire: Questionnaire, answers: Mapping[str, str]):
    expected = {q.id for q in questionnaire.questions}
    given = set(answers)
    if given != expected:
        missing = sorted(expected - given)
        extra = sorted(given - expected)
        raise InvalidAnswers(f"Faltan {missing} o sobran {extra}")
    for q in questionnaire.questions:
        if q.option(answers[q.id]) is None:
            raise InvalidAnswers(f"Opción no válida en {q.id}")


def compute(questionnaire: Questionnaire, answers: Mapping[str, str]) -> Result:
    validate(questionnaire, answers)

    rows = []
    for order, q in enumerate(questionnaire.questions):
        factor = q.option(answers[q.id]).factor
        rows.append((q, factor, order))

    risk_index = _index([(q.weight, f) for q, f, _ in rows])
    area_scores = {
        area.id: _index([(q.weight, f) for q, f, _ in rows if q.area == area.id])
        for area in questionnaire.areas
    }

    priority = {area_id: i for i, area_id in enumerate(questionnaire.area_priority)}
    candidates = sorted(
        (r for r in rows if r[1] > 0),
        key=lambda r: (-(r[0].weight * r[1]), priority[r[0].area], r[2]),
    )
    exposures = []
    used_areas = set()
    for q, _, _ in candidates:
        if q.area in used_areas:
            continue
        used_areas.add(q.area)
        exposures.append(Exposure(q.id, q.area, q.exposure_title, q.why, q.action))
        if len(exposures) == MAX_EXPOSURES:
            break

    return Result(
        risk_index=risk_index,
        level=level_for(risk_index),
        area_scores=area_scores,
        top_exposures=tuple(exposures),
    )
