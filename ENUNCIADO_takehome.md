# Prueba técnica ENERXON - Desarrollador de Software Junior

Tiempo sugerido: 3 horas. Puedes usar cualquier herramienta, incluida la IA, pero debes poder explicar cada línea de tu código.

## Contexto
En una planta de fabricación de tuberías, cada **línea** se divide en **spools** y cada spool tiene varias **juntas** (soldaduras). Cada junta pasa por: armado -> soldadura -> ensayo no destructivo (END), que puede ser aprobado o rechazado. Una junta está **terminada** solo cuando su END está aprobado. El archivo `takehome_datos.xlsx` contiene datos ficticios de un proyecto.

## Tareas
1. **Avance.** Escribe un script en Python que lea el Excel y calcule, para cada línea:
   - % de juntas terminadas
   - % de pulgadas-diámetro terminadas (suma del diámetro de las juntas terminadas / suma total)

   Entrega `avance.csv` con columnas `linea,pct_juntas,pct_pulgadas`.
2. **Calidad de datos.** Los datos tienen errores reales de digitación. Encuéntralos y entrega `errores.csv` con columnas `junta,regla` (una fila por junta con problema, y una breve descripción de la regla que falla). Decide tú cómo tratar cada error en el cálculo de avance, y explícalo.
3. **Bug.** La carpeta `app_bug/` contiene una mini aplicación web que muestra el avance por línea. Tiene un error de lógica. Encuéntralo, corrígelo y haz pasar `test_app.py` (`pytest`).
4. **Explicación (máx. 1 página).** Qué hiciste, qué supuestos tomaste, qué no alcanzaste a hacer, cómo usaste la IA y qué validarías antes de confiar en el resultado.

## Entrega
Un repositorio de GitHub (o un .zip) con el código, `avance.csv`, `errores.csv` y la explicación. Valoramos más la lógica, la honestidad y la claridad que la cantidad de código.
