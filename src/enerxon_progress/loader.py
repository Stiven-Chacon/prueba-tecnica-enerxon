"""Carga y normalización de los datos del proyecto desde el archivo Excel.

Este módulo lee takehome_datos.xlsx y deja los datos en un formato uniforme
para las reglas de calidad y el cálculo de avance. No elimina ni corrige
filas: los datos con errores se conservan tal cual para que quality.py
pueda reportarlos.
"""

from pathlib import Path

import pandas as pd

DEFAULT_SHEET = "Juntas"

# Nombre original en el Excel -> nombre normalizado (snake_case, sin tildes).
COLUMN_MAP = {
    "Línea": "linea",
    "Spool": "spool",
    "Junta": "junta",
    "Diámetro (pulg)": "diametro_pulg",
    "Estado": "estado",
    "Fecha armado": "fecha_armado",
    "Fecha soldadura": "fecha_soldadura",
    "Fecha END": "fecha_end",
}

TEXT_COLUMNS = ["linea", "spool", "junta", "estado"]
DATE_COLUMNS = ["fecha_armado", "fecha_soldadura", "fecha_end"]


def normalize(raw: pd.DataFrame) -> pd.DataFrame:
    """Devuelve una copia de ``raw`` con columnas y tipos normalizados.

    - Renombra las columnas según COLUMN_MAP.
    - Quita espacios al inicio y al final de los textos.
    - Convierte las fechas a datetime (valores no válidos quedan como NaT).
    - Convierte el diámetro a número (valores no válidos quedan como NaN).

    No elimina filas ni cambia valores sospechosos (por ejemplo, diámetros
    negativos o estados mal escritos); eso lo decide la etapa de calidad.
    """
    missing = [col for col in COLUMN_MAP if col not in raw.columns]
    if missing:
        raise ValueError(f"Faltan columnas en los datos: {missing}")

    df = raw.rename(columns=COLUMN_MAP)[list(COLUMN_MAP.values())].copy()

    for col in TEXT_COLUMNS:
        # Solo se limpian los textos; los vacíos se mantienen como faltantes.
        df[col] = df[col].map(lambda value: value.strip() if isinstance(value, str) else value)

    for col in DATE_COLUMNS:
        # format="mixed": acepta fechas de Excel y textos, cada valor por separado.
        df[col] = pd.to_datetime(df[col], errors="coerce", format="mixed")

    df["diametro_pulg"] = pd.to_numeric(df["diametro_pulg"], errors="coerce")

    return df.reset_index(drop=True)


def load_juntas(path: str | Path, sheet: str = DEFAULT_SHEET) -> pd.DataFrame:
    """Lee la hoja de juntas del Excel y la devuelve normalizada."""
    raw = pd.read_excel(path, sheet_name=sheet)
    return normalize(raw)
