# Prueba técnica ENERXON

Cálculo del avance de líneas de tubería en Python, validación de calidad de datos y corrección de un error de lógica en una mini aplicación Flask.

## Partes de la prueba

1. **Avance.** Script que calcula, para cada línea, el porcentaje de juntas terminadas y el porcentaje de pulgadas-diámetro terminadas. Una junta está terminada solo cuando su END está aprobado. El resultado se entrega en `avance.csv` (`linea,pct_juntas,pct_pulgadas`).
2. **Calidad de datos.** Detección de errores de digitación en `takehome_datos.xlsx`. El resultado se entrega en `errores.csv` (`junta,regla`).
3. **Bug.** Corrección del error de lógica en `app_bug/` y ejecución de la prueba automática (`pytest app_bug`) hasta que pase.
4. **Explicación.** Documento de máximo una página. Se agregará al final en `EXPLICACION.md`.

## Configuración

Requisito: Python 3.12.

En la carpeta del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .
```

Si PowerShell bloquea la activación del entorno virtual, ejecuta primero:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Para comprobar que la instalación funcionó:

```powershell
python -c "import sys; sys.path.insert(0, 'src'); import enerxon_progress"
pytest app_bug
```

En esta etapa, `pytest app_bug` debe fallar: el error de la mini aplicación todavía no se corrige.

## Uso

Desde la raíz del repositorio, con el entorno virtual activo:

```powershell
python -m enerxon_progress.cli
```

Por ahora genera `errores.csv` en la raíz. El cálculo de `avance.csv` se agregará en la siguiente etapa.

## Resultados

*Pendiente. Aquí se documentará cómo se generan `avance.csv` y `errores.csv`.*
