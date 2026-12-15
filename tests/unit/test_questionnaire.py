from decimal import Decimal

from scoring.questions import QUESTIONNAIRES, get_questionnaire

VALID_FACTORS = {Decimal("0"), Decimal("0.5"), Decimal("1"), Decimal("0.75")}


def test_veinte_preguntas_con_id_unico():
    q = get_questionnaire()
    ids = [x.id for x in q.questions]
    assert len(ids) == 20
    assert len(set(ids)) == 20


def test_siete_areas_representadas():
    q = get_questionnaire()
    assert {a.id for a in q.areas} == set("ABCDEFG")
    assert {x.area for x in q.questions} == set("ABCDEFG")
    assert sorted(q.area_priority) == sorted("ABCDEFG")


def test_pesos_y_factores_validos():
    for questionnaire in QUESTIONNAIRES.values():
        for x in questionnaire.questions:
            assert x.weight in (1, 2, 3)
            assert {o.factor for o in x.options} <= VALID_FACTORS
            assert len({o.id for o in x.options}) == len(x.options)
            unknown = [o for o in x.options if o.factor == Decimal("0.75")]
            assert len(unknown) == 1 and unknown[0].text == "No lo sé"


def test_todas_con_textos_de_exposicion():
    for x in get_questionnaire().questions:
        assert x.text and x.exposure_title and x.why and x.action


def test_pesos_del_brief():
    weights = {x.id: x.weight for x in get_questionnaire().questions}
    assert weights == {
        "A1": 2,
        "A2": 2,
        "A3": 1,
        "B1": 3,
        "B2": 2,
        "B3": 2,
        "C1": 3,
        "C2": 3,
        "C3": 2,
        "D1": 3,
        "D2": 2,
        "D3": 2,
        "E1": 2,
        "E2": 1,
        "E3": 1,
        "F1": 2,
        "F2": 1,
        "F3": 1,
        "G1": 2,
        "G2": 1,
    }
