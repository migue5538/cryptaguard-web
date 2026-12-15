import pytest
from django.core.cache import cache

from apps.leads.antispam import make_token
from apps.leads.models import Partner
from scoring.questions import get_questionnaire

Q = get_questionnaire()


@pytest.fixture(autouse=True)
def _clear_cache():
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def partner(db):
    return Partner.objects.create(
        name="Gestoría Demo", code="demo", status=Partner.Status.PILOTO_ACTIVO
    )


def score_data(default="buena", **overrides):
    data = {"sector": "gestoria", "employees": "10-24", "ts": make_token(), "website": ""}
    for q in Q.questions:
        data[f"q_{q.id}"] = overrides.pop(q.id, default)
    data.update(overrides)
    return data


def lead_data(**overrides):
    data = {
        "name": "Ana García",
        "company": "Talleres Norte SL",
        "email": "  Ana.Garcia@Ejemplo.ES ",
        "phone": "+34 600 000 000",
        "consent_contact": "on",
        "ts": make_token(),
        "website": "",
    }
    data.update(overrides)
    return {k: v for k, v in data.items() if v is not None}


@pytest.fixture
def submit_score(client):
    def _submit(query="", **overrides):
        return client.post("/score/enviar/" + query, score_data(**overrides))

    return _submit
