"""
Escribe un resumen de la capa oro en la pagina de la ejecucion de GitHub Actions.

GitHub le da a cada paso la variable de entorno GITHUB_STEP_SUMMARY: la ruta
de un archivo. Lo que se escriba ahi en Markdown aparece como una tabla en la
pagina de la ejecucion, sin abrir los registros de cada paso.
En el computador esa variable no existe: el resumen se muestra en la terminal.

Uso:
    python -m src.resumen_actions
"""
# ---------------------------------------------------------------------------
# IMPORTS
# ---------------------------------------------------------------------------
import os                   # os: para leer las variables de entorno
from datetime import datetime, timedelta, timezone   # fecha y hora, y la zona horaria

import pandas as pd         # pandas: para leer los Parquet de la capa oro

from src import config      # config: las rutas del proyecto


# ---------------------------------------------------------------------------
# PROGRAMA PRINCIPAL
# ---------------------------------------------------------------------------
def main() -> None:
    # La carpeta donde exportar_oro.py dejo los Parquet
    carpeta = config.RAIZ / "data" / "gold"
    # La hora de Colombia: la hora UTC menos 5 horas
    colombia = timezone(timedelta(hours=-5))
    # La fecha y la hora de ahora en Colombia, como texto: 2026-11-09 06:03
    ahora = datetime.now(colombia).strftime("%Y-%m-%d %H:%M")
    # Lista de lineas del resumen, en Markdown. Empieza con el titulo y el
    # encabezado de una tabla de dos columnas
    lineas = [
        f"### Capa oro actualizada el {ahora} (hora Colombia)",
        "",
        "| Tabla | Filas |",
        "|---|---:|",
    ]
    # Recorre los Parquet de la carpeta, en orden alfabetico
    for archivo in sorted(carpeta.glob("*.parquet")):
        # Lee el archivo y cuenta sus filas con len()
        filas = len(pd.read_parquet(archivo))
        # Agrega una fila a la tabla: el nombre sin .parquet (stem) y las
        # filas con separador de miles (:,)
        lineas.append(f"| {archivo.stem} | {filas:,} |")
    # Une las lineas en un solo texto, una debajo de otra (\n = salto de linea)
    texto = "\n".join(lineas) + "\n"
    # Lee la variable GITHUB_STEP_SUMMARY. Si no existe (en el computador),
    # os.environ.get() devuelve None
    destino = os.environ.get("GITHUB_STEP_SUMMARY")
    # Si existe, estamos en GitHub Actions...
    if destino:
        # ...se abre ese archivo en modo "a" (agregar al final) y se escribe
        with open(destino, "a", encoding="utf-8") as f:
            f.write(texto)
    # Si no existe, estamos en el computador: se muestra en la terminal
    else:
        print(texto)


# Solo se ejecuta con python -m src.resumen_actions
if __name__ == "__main__":
    # Ejecuta el programa principal
    main()
