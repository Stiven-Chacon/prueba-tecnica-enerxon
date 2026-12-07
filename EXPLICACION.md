# Explicación de la solución

## Enfoque
Dividí el problema en partes pequeñas, cada una con su propio módulo y sus pruebas: **carga** de datos (`loader.py`), **calidad** de datos (`quality.py`), **cálculo del avance** (`progress.py`) y un punto de entrada (`cli.py`) que genera `errores.csv` y `avance.csv`. Así cada parte se puede probar y explicar por separado, sin un único script difícil de mantener. Los datos originales no se modifican: primero se detectan los errores y después se decide cómo tratarlos en el cálculo.

## Decisiones
- **Terminada = solo `END aprobado`.** Es lo que dice el enunciado. `END rechazado`, `soldado`, `armado` y `pendiente` no cuentan.
- **`OK` y `soldado?` no cuentan.** No son estados del proceso y asumir que `OK` significa "aprobado" sería inventar un dato. Si se contara, el total pasaría de 68 a 70 juntas (solo cambian P-110-DX y P-180-DX). Lo confirmaría con ingeniería.
- **Duplicados:** 4 filas idénticas; se conserva la primera para no contar dos veces (373 juntas únicas).
- **Línea:** se toma del ID de la junta, porque en 2 juntas la columna `Línea` no coincide con el ID.
- **Diámetros negativos (`-10`, `-12`):** se usa el valor absoluto, interpretando el signo como error de digitación.
- **Fechas inconsistentes:** se reportan, pero no cambian el avance, que depende solo del estado.

## Calidad de datos
`errores.csv` reporta 21 juntas: duplicadas (4), estado inválido (3), diámetro inválido (2), línea inconsistente (2), soldadura antes de armado (5) y END sin fecha de soldadura (5).

## El bug
En `app_bug/app.py`, `line_progress` usaba `startswith("END")`, que también cuenta las juntas `END rechazado` como terminadas e infla el avance (el test daba 100 % en vez de 50 %). Lo cambié por `Estado == "END aprobado"`, un cambio de una línea, sin tocar el test. `pytest` pasa completo (37 pruebas).

## Resultado
68 de 373 juntas terminadas (18,23 %) y 421 de 2389 pulgadas (17,62 %). El detalle por línea está en `avance.csv`.

## Uso de IA
Usé un asistente de IA como apoyo para escribir el código. Yo definí la forma de trabajo: dividir el problema en etapas (carga, calidad, avance, bug y documentación), trabajar sobre la rama `dev` y validar cada etapa con pruebas antes de avanzar. Los commits los fui realizando por cada etapa a medida que la terminaba, en formato Conventional Commits, por lo que el historial refleja el orden real del desarrollo. Revisé cada propuesta y las decisiones de negocio, como que `OK` no cuenta como terminada, que se descartan los duplicados y que la línea se toma del ID. Entiendo cada línea del código y puedo explicarla o modificarla. La IA aceleró la escritura; el criterio y la validación fueron míos.

## Qué mejoraría con más tiempo
Confirmar con el equipo el significado de `OK` y `soldado?`, agregar un reporte de avance total del proyecto y validar formatos del ID de junta con una regla propia.