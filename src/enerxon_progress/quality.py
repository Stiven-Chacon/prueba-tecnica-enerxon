"""Reglas de calidad de datos de las juntas.

Cada regla recibe el DataFrame normalizado por loader.py y devuelve una
máscara booleana (True = la fila incumple la regla). find_errors() aplica
todas las reglas y arma la tabla junta,regla que se exporta a errores.csv.

Este módulo solo detecta errores; no modifica ni elimina datos.
"""

import pandas as pd

VALID_STATES = {"pendiente", "armado", "soldado", "END aprobado", "END rechazado"}

# El ID de una junta tiene la forma <línea>-S<nn>-W<nn>, por ejemplo
# P-110-DX-S03-W04 pertenece a la línea P-110-DX.
JUNTA_ID_PATTERN = r"^(?P<linea>.+)-S\d+-W\d+$"


def linea_desde_junta(junta: pd.Series) -> pd.Series:
    """Extrae la línea del ID de cada junta (NaN si el ID no tiene el formato)."""
    return junta.str.extract(JUNTA_ID_PATTERN)["linea"]


def junta_duplicada(df: pd.DataFrame) -> pd.Series:
    """El ID de junta aparece más de una vez."""
    return df["junta"].duplicated(keep=False)


def estado_invalido(df: pd.DataFrame) -> pd.Series:
    """El estado no es uno de los estados del proceso."""
    return ~df["estado"].isin(VALID_STATES)


def diametro_invalido(df: pd.DataFrame) -> pd.Series:
    """El diámetro falta, no es numérico o no es mayor que cero."""
    return ~(df["diametro_pulg"] > 0)


def linea_inconsistente(df: pd.DataFrame) -> pd.Series:
    """La columna Línea no coincide con la línea que indica el ID de la junta."""
    return linea_desde_junta(df["junta"]) != df["linea"]


def soldadura_antes_de_armado(df: pd.DataFrame) -> pd.Series:
    """La fecha de soldadura es anterior a la fecha de armado."""
    # Si falta alguna de las dos fechas, la comparación da False (no se marca).
    return df["fecha_soldadura"] < df["fecha_armado"]


def end_antes_de_soldadura(df: pd.DataFrame) -> pd.Series:
    """La fecha del END es anterior a la fecha de soldadura."""
    return df["fecha_end"] < df["fecha_soldadura"]


def end_sin_soldadura(df: pd.DataFrame) -> pd.Series:
    """Hay fecha de END pero no hay fecha de soldadura."""
    return df["fecha_end"].notna() & df["fecha_soldadura"].isna()


# El orden define el orden de las reglas en errores.csv para una misma junta.
RULES = {
    "junta_duplicada": junta_duplicada,
    "estado_invalido": estado_invalido,
    "diametro_invalido": diametro_invalido,
    "linea_inconsistente": linea_inconsistente,
    "soldadura_antes_de_armado": soldadura_antes_de_armado,
    "end_antes_de_soldadura": end_antes_de_soldadura,
    "end_sin_soldadura": end_sin_soldadura,
}


def find_errors(df: pd.DataFrame) -> pd.DataFrame:
    """Aplica todas las reglas y devuelve una fila por cada par (junta, regla).

    Una junta duplicada se reporta una sola vez por regla, aunque aparezca
    en varias filas.
    """
    frames = []
    for regla, rule in RULES.items():
        mask = rule(df).fillna(False).astype(bool)
        frames.append(pd.DataFrame({"junta": df.loc[mask, "junta"], "regla": regla}))

    errors = pd.concat(frames, ignore_index=True).drop_duplicates()
    rule_order = {regla: i for i, regla in enumerate(RULES)}
    errors = errors.sort_values(
        ["junta", "regla"], key=lambda col: col.map(rule_order) if col.name == "regla" else col
    )
    return errors.reset_index(drop=True)
