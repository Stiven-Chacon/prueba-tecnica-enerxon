"""Punto de entrada de la aplicación.

Carga los datos, aplica las reglas de calidad y calcula el avance por línea.
Escribe errores.csv y avance.csv.
Uso (desde la raíz del repositorio):

    python -m enerxon_progress.cli
"""

import argparse
from pathlib import Path

from enerxon_progress.loader import load_juntas
from enerxon_progress.progress import line_progress, totals
from enerxon_progress.quality import find_errors

DEFAULT_DATA = Path("takehome_datos.xlsx")
DEFAULT_OUTPUT_DIR = Path(".")


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Calidad de datos y avance de juntas de tubería.")
    parser.add_argument("--datos", type=Path, default=DEFAULT_DATA, help="Excel de entrada.")
    parser.add_argument(
        "--salida", type=Path, default=DEFAULT_OUTPUT_DIR, help="Carpeta donde se escriben los CSV."
    )
    return parser.parse_args(argv)


def main(argv=None) -> None:
    args = parse_args(argv)
    juntas = load_juntas(args.datos)

    errores = find_errors(juntas)
    args.salida.mkdir(parents=True, exist_ok=True)
    errores_path = args.salida / "errores.csv"
    errores.to_csv(errores_path, index=False, encoding="utf-8")

    print(f"{len(errores)} errores en {errores['junta'].nunique()} juntas -> {errores_path}")

    avance = line_progress(juntas)
    avance_path = args.salida / "avance.csv"
    avance.to_csv(avance_path, index=False, encoding="utf-8")

    total = totals(juntas)
    print(
        f"{len(avance)} líneas -> {avance_path} "
        f"({total['juntas_terminadas']}/{total['juntas_total']} juntas, "
        f"{total['pulgadas_terminadas']:g}/{total['pulgadas_total']:g} pulgadas terminadas)"
    )


if __name__ == "__main__":
    main()
