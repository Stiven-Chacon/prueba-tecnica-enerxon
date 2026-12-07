from pathlib import Path

import pandas as pd
import pytest

from enerxon_progress.loader import load_juntas
from enerxon_progress.quality import (
    diametro_invalido,
    end_antes_de_soldadura,
    end_sin_soldadura,
    estado_invalido,
    find_errors,
    junta_duplicada,
    linea_desde_junta,
    linea_inconsistente,
    soldadura_antes_de_armado,
)

DATA_FILE = Path(__file__).resolve().parents[1] / "takehome_datos.xlsx"


def make_juntas(*rows):
    """Arma un DataFrame normalizado con valores por defecto válidos."""
    base = {
        "linea": "P-100-SS",
        "spool": "P-100-SS-S01",
        "junta": "P-100-SS-S01-W01",
        "diametro_pulg": 4,
        "estado": "END aprobado",
        "fecha_armado": pd.Timestamp("2026-09-01"),
        "fecha_soldadura": pd.Timestamp("2026-09-05"),
        "fecha_end": pd.Timestamp("2026-09-10"),
    }
    return pd.DataFrame([{**base, **row} for row in rows])


def test_valid_row_has_no_errors():
    assert find_errors(make_juntas({})).empty


def test_linea_desde_junta():
    juntas = pd.Series(["P-110-DX-S03-W04", "formato-raro"])
    result = linea_desde_junta(juntas)
    assert result[0] == "P-110-DX"
    assert pd.isna(result[1])


def test_junta_duplicada_marks_every_repeated_row():
    df = make_juntas({}, {}, {"junta": "P-100-SS-S01-W02"})
    assert junta_duplicada(df).tolist() == [True, True, False]


@pytest.mark.parametrize(
    "estado, invalid",
    [("END aprobado", False), ("END rechazado", False), ("pendiente", False), ("OK", True), ("soldado?", True)],
)
def test_estado_invalido(estado, invalid):
    assert estado_invalido(make_juntas({"estado": estado})).iloc[0] == invalid


@pytest.mark.parametrize("diametro, invalid", [(4, False), (-10, True), (0, True), (float("nan"), True)])
def test_diametro_invalido(diametro, invalid):
    assert diametro_invalido(make_juntas({"diametro_pulg": diametro})).iloc[0] == invalid


def test_linea_inconsistente():
    df = make_juntas({}, {"linea": "P-170-DX", "junta": "P-160-DX-S02-W02"})
    assert linea_inconsistente(df).tolist() == [False, True]


def test_soldadura_antes_de_armado_ignores_missing_dates():
    df = make_juntas(
        {"fecha_soldadura": pd.Timestamp("2026-08-30")},
        {"fecha_soldadura": pd.NaT, "fecha_end": pd.NaT, "estado": "armado"},
    )
    assert soldadura_antes_de_armado(df).tolist() == [True, False]


def test_end_antes_de_soldadura():
    df = make_juntas({}, {"fecha_end": pd.Timestamp("2026-09-04")})
    assert end_antes_de_soldadura(df).tolist() == [False, True]


def test_end_sin_soldadura():
    df = make_juntas({}, {"fecha_soldadura": pd.NaT})
    assert end_sin_soldadura(df).tolist() == [False, True]


def test_find_errors_reports_duplicates_once_and_multiple_rules():
    df = make_juntas({}, {}, {"junta": "P-100-SS-S01-W02", "estado": "OK", "diametro_pulg": -2})
    errors = find_errors(df)
    assert list(errors.columns) == ["junta", "regla"]
    assert errors.values.tolist() == [
        ["P-100-SS-S01-W01", "junta_duplicada"],
        ["P-100-SS-S01-W02", "estado_invalido"],
        ["P-100-SS-S01-W02", "diametro_invalido"],
    ]


def test_find_errors_on_project_data():
    errors = find_errors(load_juntas(DATA_FILE))
    by_rule = errors.groupby("regla")["junta"].apply(set).to_dict()

    assert by_rule == {
        "junta_duplicada": {"P-140-CS-S05-W03", "P-140-CS-S05-W06", "P-160-DX-S08-W03", "P-170-DX-S09-W02"},
        "estado_invalido": {"P-110-DX-S03-W04", "P-180-DX-S04-W06", "P-180-DX-S01-W01"},
        "diametro_invalido": {"P-110-DX-S02-W04", "P-140-CS-S06-W04"},
        "linea_inconsistente": {"P-160-DX-S02-W02", "P-190-SS-S04-W01"},
        "soldadura_antes_de_armado": {
            "P-110-DX-S03-W02",
            "P-150-SS-S06-W02",
            "P-160-DX-S03-W04",
            "P-160-DX-S05-W02",
            "P-190-SS-S07-W02",
        },
        "end_sin_soldadura": {
            "P-120-CS-S05-W06",
            "P-120-CS-S06-W04",
            "P-160-DX-S01-W04",
            "P-170-DX-S04-W01",
            "P-170-DX-S06-W04",
        },
    }
    assert errors["junta"].nunique() == 21
