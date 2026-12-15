from scoring.engine import compute
from scoring.questions import EXAMPLE_ANSWERS, get_questionnaire


def example_result():
    return compute(get_questionnaire(), EXAMPLE_ANSWERS)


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
