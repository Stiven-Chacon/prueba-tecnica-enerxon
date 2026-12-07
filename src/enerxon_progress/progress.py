"""Cálculo del porcentaje de avance por línea.

Una junta se considera terminada solo cuando su estado es exactamente
"END aprobado" (el enunciado dice que solo un END aprobado cuenta). Cualquier
otro estado, incluidos los inválidos como "OK" o "soldado?", NO cuenta como
terminado: no se asume qué quisieron decir.

Cómo se tratan los errores de calidad en el cálculo:
- Juntas duplicadas (filas idénticas): se conserva la primera y se descarta el resto.
- Línea inconsistente: se usa la línea que indica el ID de la junta.
- Diámetro negativo: se usa su valor absoluto (el signo es un error de digitación).
- El resto de errores (fechas) no cambia si la junta está terminada, así que no se corrigen.
"""

import pandas as pd

from enerxon_progress.quality import linea_desde_junta

ESTADO_TERMINADO = "END aprobado"


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Aplica las decisiones de tratamiento y devuelve las juntas listas para calcular."""
    juntas = df.drop_duplicates(keep="first").copy()
    # Si el ID no tiene el formato esperado, se conserva la línea de la columna.
    juntas["linea"] = linea_desde_junta(juntas["junta"]).fillna(juntas["linea"])
    juntas["diametro_pulg"] = juntas["diametro_pulg"].abs()
    juntas["terminada"] = juntas["estado"] == ESTADO_TERMINADO
    return juntas


def line_progress(df: pd.DataFrame) -> pd.DataFrame:
    """Devuelve linea, pct_juntas y pct_pulgadas (redondeados a 2 decimales)."""
    juntas = prepare(df)
    juntas["pulgadas_terminadas"] = juntas["diametro_pulg"].where(juntas["terminada"], 0)

    grouped = juntas.groupby("linea").agg(
        juntas_total=("junta", "size"),
        juntas_terminadas=("terminada", "sum"),
        pulgadas_total=("diametro_pulg", "sum"),
        pulgadas_terminadas=("pulgadas_terminadas", "sum"),
    )

    result = pd.DataFrame(
        {
            "pct_juntas": (100 * grouped["juntas_terminadas"] / grouped["juntas_total"]).round(2),
            "pct_pulgadas": (100 * grouped["pulgadas_terminadas"] / grouped["pulgadas_total"]).round(2),
        }
    )
    return result.reset_index().sort_values("linea").reset_index(drop=True)


def totals(df: pd.DataFrame) -> dict:
    """Totales del proyecto (juntas y pulgadas terminadas / totales), útiles para verificar."""
    juntas = prepare(df)
    done = juntas[juntas["terminada"]]
    return {
        "juntas_terminadas": int(len(done)),
        "juntas_total": int(len(juntas)),
        "pulgadas_terminadas": float(done["diametro_pulg"].sum()),
        "pulgadas_total": float(juntas["diametro_pulg"].sum()),
    }
