from datetime import datetime
from pathlib import Path

import pandas as pd
import pytest

from enerxon_progress.loader import COLUMN_MAP, load_juntas, normalize

DATA_FILE = Path(__file__).resolve().parents[1] / "takehome_datos.xlsx"


@pytest.fixture
def raw_rows():
    return pd.DataFrame(
        {
            "Línea": [" P-100-SS ", "P-100-SS"],
            "Spool": ["P-100-SS-S01", "P-100-SS-S01 "],
            "Junta": ["P-100-SS-S01-W01", " P-100-SS-S01-W02"],
            "Diámetro (pulg)": ["4", -10],
            "Estado": ["END aprobado ", "armado"],
            "Fecha armado": ["2026-09-26", datetime(2026, 9, 14)],
            "Fecha soldadura": ["2026-10-03", None],
            "Fecha END": ["no es fecha", None],
        }
    )


def test_normalize_renames_columns_to_snake_case(raw_rows):
    df = normalize(raw_rows)
    assert list(df.columns) == list(COLUMN_MAP.values())


def test_normalize_strips_text_values(raw_rows):
    df = normalize(raw_rows)
    assert df.loc[0, "linea"] == "P-100-SS"
    assert df.loc[1, "spool"] == "P-100-SS-S01"
    assert df.loc[1, "junta"] == "P-100-SS-S01-W02"
    assert df.loc[0, "estado"] == "END aprobado"


def test_normalize_parses_dates_and_keeps_invalid_as_missing(raw_rows):
    df = normalize(raw_rows)
    assert df.loc[0, "fecha_armado"] == pd.Timestamp("2026-09-26")
    assert df.loc[1, "fecha_armado"] == pd.Timestamp("2026-09-14")
    assert pd.isna(df.loc[1, "fecha_soldadura"])
    assert pd.isna(df.loc[0, "fecha_end"])


def test_normalize_converts_diameter_without_fixing_values(raw_rows):
    df = normalize(raw_rows)
    assert df.loc[0, "diametro_pulg"] == 4
    # El diámetro negativo se conserva: lo reporta la etapa de calidad.
    assert df.loc[1, "diametro_pulg"] == -10


def test_normalize_does_not_drop_rows_or_modify_input(raw_rows):
    original = raw_rows.copy()
    duplicated = pd.concat([raw_rows, raw_rows], ignore_index=True)
    assert len(normalize(duplicated)) == 4
    pd.testing.assert_frame_equal(raw_rows, original)


def test_normalize_fails_when_a_column_is_missing(raw_rows):
    with pytest.raises(ValueError, match="Estado"):
        normalize(raw_rows.drop(columns=["Estado"]))


def test_load_juntas_reads_project_file():
    df = load_juntas(DATA_FILE)
    assert len(df) == 377
    assert list(df.columns) == list(COLUMN_MAP.values())
    assert pd.api.types.is_datetime64_any_dtype(df["fecha_soldadura"])
    assert pd.api.types.is_numeric_dtype(df["diametro_pulg"])
