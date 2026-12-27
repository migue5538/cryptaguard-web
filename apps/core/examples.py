from scoring.engine import compute
from scoring.questions import BAD, EXAMPLE_ANSWERS, GOOD, PARTIAL, UNKNOWN, get_questionnaire

SAMPLE_QUESTION = "D1"
RISK_LABELS = {GOOD: "Nada", PARTIAL: "La mitad", BAD: "El máximo", UNKNOWN: "Tres cuartos"}


def example_result():
    return compute(get_questionnaire(), EXAMPLE_ANSWERS)


def sample_question():
    """Pregunta real que se enseña en Inicio, con la respuesta que dio la empresa de ejemplo."""
    question = get_questionnaire().question(SAMPLE_QUESTION)
    return {
        "text": question.text,
        "options": [{"text": o.text, "risk": RISK_LABELS[o.factor]} for o in question.options],
        "example_answer": question.option(EXAMPLE_ANSWERS[SAMPLE_QUESTION]).text,
        "exposure_title": question.exposure_title,
        "why": question.why,
        "action": question.action,
    }


def area_rows(questionnaire, area_scores):
    from scoring.engine import level_for

    return [
        {
            "id": a.id,
            "name": a.name,
            "value": area_scores[a.id],
            "level": level_for(area_scores[a.id]),
        }
        for a in questionnaire.areas
    ]
