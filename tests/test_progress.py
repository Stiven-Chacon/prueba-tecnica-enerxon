from pathlib import Path

import pandas as pd
import pytest

from enerxon_progress import cli
from enerxon_progress.loader import load_juntas
from enerxon_progress.progress import ESTADO_TERMINADO, line_progress, prepare, totals

DATA_FILE = Path(__file__).resolve().parents[1] / "takehome_datos.xlsx"


def make_juntas(*rows):
    base = {
        "linea": "P-100-SS",
        "spool": "P-100-SS-S01",
        "junta": "P-100-SS-S01-W01",
        "diametro_pulg": 4,
        "estado": ESTADO_TERMINADO,
        "fecha_armado": pd.NaT,
        "fecha_soldadura": pd.NaT,
        "fecha_end": pd.NaT,
    }
    return pd.DataFrame([{**base, **row} for row in rows])


def test_only_end_aprobado_counts_as_done():
    df = make_juntas(
        {"junta": "P-100-SS-S01-W01", "estado": "END aprobado"},
        {"junta": "P-100-SS-S01-W02", "estado": "END rechazado"},
        {"junta": "P-100-SS-S01-W03", "estado": "soldado"},
        {"junta": "P-100-SS-S01-W04", "estado": "pendiente"},
    )
    result = line_progress(df).iloc[0]
    assert result["pct_juntas"] == 25.0
    assert result["pct_pulgadas"] == 25.0


def test_invalid_states_do_not_count_as_done():
    df = make_juntas(
        {"junta": "P-100-SS-S01-W01", "estado": "OK"},
        {"junta": "P-100-SS-S01-W02", "estado": "soldado?"},
    )
    assert line_progress(df).iloc[0]["pct_juntas"] == 0.0


def test_estado_must_match_exactly_after_strip():
    df = make_juntas({"estado": "end aprobado"})
    assert line_progress(df).iloc[0]["pct_juntas"] == 0.0


def test_exact_duplicates_are_dropped_keeping_first():
    df = make_juntas({}, {}, {"junta": "P-100-SS-S01-W02", "estado": "armado"})
    assert len(prepare(df)) == 2
    assert line_progress(df).iloc[0]["pct_juntas"] == 50.0


def test_line_is_taken_from_junta_id():
    df = make_juntas(
        {"junta": "P-160-DX-S02-W01", "linea": "P-160-DX"},
        {"junta": "P-160-DX-S02-W02", "linea": "P-170-DX", "estado": "armado"},
    )
    result = line_progress(df)
    assert result["linea"].tolist() == ["P-160-DX"]
    assert result.iloc[0]["pct_juntas"] == 50.0


def test_negative_diameter_uses_absolute_value():
    df = make_juntas(
        {"junta": "P-100-SS-S01-W01", "diametro_pulg": -10},
        {"junta": "P-100-SS-S01-W02", "diametro_pulg": 30, "estado": "armado"},
    )
    assert line_progress(df).iloc[0]["pct_pulgadas"] == 25.0


def test_percentages_are_rounded_to_two_decimals():
    df = make_juntas(
        {"junta": "P-100-SS-S01-W01"},
        {"junta": "P-100-SS-S01-W02", "estado": "armado"},
        {"junta": "P-100-SS-S01-W03", "estado": "armado"},
    )
    assert line_progress(df).iloc[0]["pct_juntas"] == 33.33


def test_result_has_exact_columns_sorted_by_line():
    df = make_juntas(
        {"linea": "P-110-DX", "junta": "P-110-DX-S01-W01"},
        {"linea": "P-100-SS", "junta": "P-100-SS-S01-W01"},
    )
    result = line_progress(df)
    assert list(result.columns) == ["linea", "pct_juntas", "pct_pulgadas"]
    assert result["linea"].tolist() == ["P-100-SS", "P-110-DX"]


def test_totals():
    df = make_juntas(
        {"junta": "P-100-SS-S01-W01", "diametro_pulg": 4},
        {"junta": "P-100-SS-S01-W02", "diametro_pulg": 6, "estado": "armado"},
    )
    assert totals(df) == {
        "juntas_terminadas": 1,
        "juntas_total": 2,
        "pulgadas_terminadas": 4.0,
        "pulgadas_total": 10.0,
    }


def test_progress_on_project_data():
    juntas = load_juntas(DATA_FILE)
    assert totals(juntas) == {
        "juntas_terminadas": 68,
        "juntas_total": 373,
        "pulgadas_terminadas": 421.0,
        "pulgadas_total": 2389.0,
    }
    result = line_progress(juntas).set_index("linea")
    assert len(result) == 12
    assert result.loc["P-100-SS"].tolist() == [22.22, 25.0]
    assert result.loc["P-110-DX"].tolist() == [0.0, 0.0]
    assert result.loc["P-180-DX"].tolist() == [14.29, 12.04]


def test_cli_writes_both_csv_files(tmp_path):
    cli.main(["--datos", str(DATA_FILE), "--salida", str(tmp_path)])
    avance = pd.read_csv(tmp_path / "avance.csv")
    errores = pd.read_csv(tmp_path / "errores.csv")
    assert list(avance.columns) == ["linea", "pct_juntas", "pct_pulgadas"]
    assert len(avance) == 12
    assert list(errores.columns) == ["junta", "regla"]
    assert len(errores) == 21