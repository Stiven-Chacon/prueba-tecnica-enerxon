# Prueba técnica ENERXON

Cálculo del avance de líneas de tubería en Python (por juntas y por pulgadas-diámetro), validación de la calidad de los datos y corrección de un error de lógica en una mini aplicación Flask.

El enunciado completo está en `ENUNCIADO_takehome.md` y los datos en `takehome_datos.xlsx` (hoja `Juntas`, 377 filas).

## Qué hace el proyecto

1. **Avance** → `avance.csv` (`linea,pct_juntas,pct_pulgadas`). Para cada línea calcula el porcentaje de juntas terminadas y el de pulgadas-diámetro terminadas.
2. **Calidad de datos** → `errores.csv` (`junta,regla`). Una fila por cada junta con problema y la regla que incumple.
3. **Bug** → `app_bug/app.py`. La función `line_progress` contaba como terminadas las juntas `END rechazado` porque comprobaba `startswith("END")`. Ahora cuenta solo `Estado == "END aprobado"` y `app_bug/test_app.py` pasa.
4. **README** (este documento), con las decisiones tomadas.

## Configuración

Requisito: Python 3.12. Desde la raíz del repositorio (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .
```

`pip install -e .` instala el paquete `enerxon_progress` (código en `src/`) para poder ejecutarlo con `python -m`.

Si PowerShell bloquea la activación del entorno virtual, ejecuta antes:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## Uso

```powershell
python -m enerxon_progress.cli
```

Lee `takehome_datos.xlsx` y escribe en la raíz del repositorio:

- `errores.csv`: errores de calidad detectados.
- `avance.csv`: avance por línea.

Opciones: `--datos <ruta.xlsx>` para usar otro Excel y `--salida <carpeta>` para escribir los CSV en otra carpeta.

Para ver la mini aplicación web (desde la carpeta `app_bug`, porque lee `../takehome_datos.xlsx`):

```powershell
cd app_bug
python app.py
```

## Pruebas

```powershell
pytest
```

Ejecuta las pruebas del paquete (`tests/`) y las de la mini aplicación (`app_bug/`), según `pytest.ini`.

## Supuestos y decisiones

**Qué cuenta como terminada.** Una junta está terminada solo si su estado es exactamente `END aprobado` (después de quitar espacios). Es lo que dice el enunciado. `END rechazado`, `soldado`, `armado` y `pendiente` no cuentan.

**Estados `OK` y `soldado?`.** Son estados inválidos (no pertenecen al proceso armado → soldadura → END) y **no cuentan como terminados**. No asumo qué quisieron decir: contar `OK` como aprobado sería inventar un dato. El impacto es pequeño pero visible:

| Criterio | Juntas terminadas | Pulgadas terminadas |
|---|---|---|
| `OK` no cuenta (decisión adoptada) | 68 de 373 | 421 de 2389 |
| `OK` cuenta como aprobado (alternativa) | 70 de 373 | 435 de 2389 |

Solo cambian dos líneas (cada una tiene una junta `OK`): P-110-DX y P-180-DX. Antes de dar el resultado por definitivo, esta decisión se confirmaría con ingeniería.

**Duplicados.** Hay 4 juntas repetidas, y en cada una las dos filas son idénticas. Se conserva la primera, quedan 373 juntas únicas y no se cuentan dos veces.

**Línea.** Se toma del ID de la junta (por ejemplo, `P-160-DX-S02-W02` pertenece a `P-160-DX`), no de la columna `Línea`, porque en 2 juntas esa columna no coincide con el ID.

**Diámetros negativos.** Se usa el valor absoluto (`-10` → `10`, `-12` → `12`): el signo se interpreta como error de digitación. Se reportan igualmente en `errores.csv`.

**Fechas.** Los errores de fechas se reportan pero no se corrigen: no cambian si una junta está terminada, que depende solo del estado.

**Redondeo.** Los porcentajes se redondean a 2 decimales. El porcentaje de pulgadas es suma de diámetros terminados / suma total de diámetros de la línea.

## Reglas de calidad

`errores.csv` contiene **21 juntas**, cada una con una sola regla. Los datos originales no se modifican: las reglas solo detectan.

| Regla | Qué comprueba | Juntas |
|---|---|---|
| `junta_duplicada` | El ID de la junta aparece más de una vez | 4 |
| `estado_invalido` | El estado no es `pendiente`, `armado`, `soldado`, `END aprobado` o `END rechazado` (`OK` ×2, `soldado?` ×1) | 3 |
| `diametro_invalido` | El diámetro falta o no es mayor que cero | 2 |
| `linea_inconsistente` | La columna `Línea` no coincide con la línea del ID de la junta | 2 |
| `soldadura_antes_de_armado` | La fecha de soldadura es anterior a la de armado | 5 |
| `end_sin_soldadura` | Hay fecha de END pero no de soldadura | 5 |
| `end_antes_de_soldadura` | La fecha de END es anterior a la de soldadura | 0 |

## Resultados

Contenido actual de `avance.csv` (criterio adoptado: `OK` no cuenta como terminada):

| Línea | % juntas | % pulgadas |
|---|---|---|
| P-100-SS | 22.22 | 25.00 |
| P-110-DX | 0.00 | 0.00 |
| P-120-CS | 23.33 | 22.33 |
| P-130-CS | 29.03 | 20.67 |
| P-140-CS | 24.39 | 24.52 |
| P-150-SS | 20.00 | 18.25 |
| P-160-DX | 28.95 | 32.64 |
| P-170-DX | 14.89 | 14.47 |
| P-180-DX | 14.29 | 12.04 |
| P-190-SS | 15.00 | 16.46 |
| P-200-DX | 6.25 | 11.49 |
| P-210-DX | 17.65 | 22.34 |

Total del proyecto: 68 de 373 juntas y 421 de 2389 pulgadas terminadas.

## Estructura del proyecto

```text
.
├── ENUNCIADO_takehome.md        # Enunciado original
├── takehome_datos.xlsx          # Datos de entrada
├── avance.csv                   # Resultado: avance por línea
├── errores.csv                  # Resultado: errores de calidad
├── app_bug/
│   ├── app.py                   # Mini app Flask (bug corregido)
│   └── test_app.py              # Prueba original, sin modificar
├── src/enerxon_progress/
│   ├── loader.py                # Lee el Excel y normaliza columnas y tipos
│   ├── quality.py               # Reglas de calidad de datos
│   ├── progress.py              # Cálculo del avance por línea
│   └── cli.py                   # Punto de entrada: escribe los dos CSV
├── tests/                       # Pruebas del paquete (loader, calidad, avance)
├── pyproject.toml               # Definición del paquete
├── pytest.ini                   # Configuración de pytest
└── requirements.txt             # Dependencias
```