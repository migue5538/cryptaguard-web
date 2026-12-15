import pytest

from scoring.engine import InvalidAnswers, compute, level_for
from scoring.questions import EXAMPLE_ANSWERS, get_questionnaire

Q = get_questionnaire()
IDS = [q.id for q in Q.questions]


def answers(default="buena", **overrides):
    data = dict.fromkeys(IDS, default)
    data.update(overrides)
    return data


def exposure_ids(result):
    return [e.question_id for e in result.top_exposures]


def test_todo_bien_da_cero_y_bajo():
    r = compute(Q, answers("buena"))
    assert (r.risk_index, r.level) == (0, "bajo")
    assert r.top_exposures == ()
    assert set(r.area_scores.values()) == {0}


def test_todo_mal_da_cien_y_alto():
    r = compute(Q, answers("mala"))
    assert (r.risk_index, r.level) == (100, "alto")
    assert set(r.area_scores.values()) == {100}


def test_todo_no_lo_se_da_75_y_alto():
    r = compute(Q, answers("nolose"))
    assert (r.risk_index, r.level) == (75, "alto")


@pytest.mark.parametrize(
    ("index", "level"),
    [(0, "bajo"), (34, "bajo"), (35, "medio"), (64, "medio"), (65, "alto"), (100, "alto")],
)
def test_niveles_en_fronteras(index, level):
    assert level_for(index) == level


# Σ pesos = 38. Los juegos de respuestas caen exactamente en cada frontera.
FRONTERA_34 = dict(B1="mala", C1="mala", C2="mala", D1="mala", G2="mala")  # 13 → 34,2
FRONTERA_35 = dict(B1="mala", C1="mala", C2="mala", D1="mala", A3="nolose", E2="parcial")
FRONTERA_64 = dict(
    B1="mala",
    C1="mala",
    C2="mala",
    D1="mala",
    A1="mala",
    A2="mala",
    B2="mala",
    B3="mala",
    C3="mala",
    G2="mala",
    A3="nolose",
    E2="parcial",
)  # 24,25 → 63,8
FRONTERA_65 = {**FRONTERA_64, "E3": "parcial"}  # 24,75 → 65,1


@pytest.mark.parametrize(
    ("overrides", "index", "level"),
    [
        (FRONTERA_34, 34, "bajo"),
        (FRONTERA_35, 35, "medio"),
        (FRONTERA_64, 64, "medio"),
        (FRONTERA_65, 65, "alto"),
    ],
)
def test_calculo_en_fronteras(overrides, index, level):
    r = compute(Q, answers(**overrides))
    assert (r.risk_index, r.level) == (index, level)


def test_redondeo_half_up():
    # Σ = 4,75 → 100 × 4,75 / 38 = 12,5 → 13 (round() de Python daría 12).
    r = compute(Q, answers(A1="mala", A2="mala", A3="nolose"))
    assert r.risk_index == 13
    assert r.area_scores["A"] == 95


def test_desempate_por_prioridad_de_area():
    r = compute(Q, answers(A1="mala", D2="mala", C3="mala", B2="mala"))
    assert exposure_ids(r) == ["A1", "D2", "C3"]


def test_desempate_areas_bajas():
    r = compute(Q, answers(G1="mala", F1="mala", E1="mala", B3="mala"))
    assert exposure_ids(r) == ["B3", "E1", "F1"]


def test_impacto_mayor_gana_a_la_prioridad():
    r = compute(Q, answers(A3="mala", D1="parcial"))
    assert exposure_ids(r) == ["D1", "A3"]


def test_maximo_una_exposicion_por_area():
    r = compute(Q, answers(B1="mala", B2="mala", B3="mala"))
    assert exposure_ids(r) == ["B1"]


def test_dentro_de_un_area_gana_el_orden_de_la_pregunta():
    r = compute(Q, answers(C2="mala", C1="mala"))
    assert exposure_ids(r) == ["C1"]


def test_menos_de_tres_exposiciones():
    r = compute(Q, answers(A3="parcial"))
    assert exposure_ids(r) == ["A3"]


def test_exposicion_lleva_sus_textos():
    r = compute(Q, answers(D1="mala"))
    e = r.top_exposures[0]
    assert e.title == "Cambios de cuenta sin verificar"
    assert e.action.startswith("Confirma siempre por teléfono")
    assert e.as_dict()["area"] == "D"


def test_determinista():
    a = answers(A1="nolose", B1="parcial", G1="mala")
    assert compute(Q, a) == compute(Q, a)


def test_ejemplo_de_inicio():
    r = compute(Q, EXAMPLE_ANSWERS)
    assert (r.risk_index, r.level) == (68, "alto")
    assert exposure_ids(r) == ["D1", "C2", "B1"]


@pytest.mark.parametrize(
    "bad",
    [
        {k: "buena" for k in IDS[:-1]},
        {**answers(), "Z9": "buena"},
        {**answers(), "A1": "inventada"},
    ],
)
def test_respuestas_invalidas(bad):
    with pytest.raises(InvalidAnswers):
        compute(Q, bad)
