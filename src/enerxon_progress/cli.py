"""Punto de entrada de la aplicación.

Carga los datos, aplica las reglas de calidad y escribe errores.csv.
Uso (desde la raíz del repositorio):

    python -m enerxon_progress.cli
"""

import argparse
from pathlib import Path

from enerxon_progress.loader import load_juntas
from enerxon_progress.quality import find_errors

DEFAULT_DATA = Path("takehome_datos.xlsx")
DEFAULT_OUTPUT_DIR = Path(".")


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Calidad de datos de juntas de tubería.")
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


if __name__ == "__main__":
    main()
