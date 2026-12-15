from scoring.engine import compute
from scoring.questions import get_questionnaire

from .models import ScoreSubmission

LEVEL_MESSAGES = {
    "bajo": "Tienes buenas bases. Revisa los puntos de abajo para mantenerlas.",
    "medio": "Hay huecos que un fraude o un error común podría aprovechar.",
    "alto": "Tu empresa está expuesta en puntos que suelen provocar pérdidas reales.",
}


def create_submission(questionnaire, answers, profile, attribution):
    result = compute(questionnaire, answers)
    return ScoreSubmission.objects.create(
        questionnaire_version=questionnaire.version,
        answers=answers,
        profile=profile,
        risk_index=result.risk_index,
        level=result.level,
        area_scores=result.area_scores,
        top_exposures=[e.as_dict() for e in result.top_exposures],
        partner=attribution.partner,
        **attribution.utm,
    )


def exposures_with_area(submission):
    q = get_questionnaire(submission.questionnaire_version)
    return [{**e, "area_name": q.area(e["area"]).name} for e in submission.top_exposures]
