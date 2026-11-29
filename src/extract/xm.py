"""
Fuente 1 - API REST de XM (operador del mercado eléctrico colombiano).
  - Método POST con cuerpo JSON.
  - Máximo 30 días por consulta: se utilizan ventanas.
  - No requiere usuario ni clave.
Documentación: https://github.com/EquipoAnaliticaXM/API_XM
"""

import pandas as pd

from src import config
from src.utils import guardar_bronce, http_json, log, ventanas, ya_existe


def aplanar(respuesta: dict, periodo: str) -> list:
    """Convierte la respuesta JSON de XM en filas planas."""
    filas = []

    if periodo == "hourly":
        entidades_clave = "HourlyEntities"
    elif periodo == "lists":
        entidades_clave = "ListEntities"
    else:
        entidades_clave = "DailyEntities"

    for item in respuesta.get("Items", []):
        fecha = item.get("Date")

        for entidad in item.get(entidades_clave, []):
            if periodo == "hourly":
                fila = {
                    "Date": fecha,
                    "Id": entidad.get("Id"),
                    **entidad.get("Values", {}),
                }
            elif periodo == "lists":
                fila = {
                    "Date": fecha,
                    "Id": entidad.get("Id"),
                    **entidad.get("Values", {}),
                }
            else:
                fila = {
                    "Date": fecha,
                    "Id": entidad.get("Id"),
                    "Value": entidad.get("Value"),
                }

            filas.append(fila)

    return filas


def extraer_metrica(
    metrica: str,
    entidad: str,
    periodo: str,
    nombre: str,
    desde,
    forzar: bool = False,
) -> None:
    """Descarga una métrica de XM en ventanas y la guarda en Bronze."""

    if ya_existe(nombre, forzar):
        return

    url = config.XM_URL.format(periodo=periodo)
    filas = []

    for inicio, fin in ventanas(desde, config.FECHA_FIN, config.XM_MAX_DIAS):
        cuerpo = {
            "MetricId": metrica,
            "Entity": entidad,
            "StartDate": str(inicio),
            "EndDate": str(fin),
            "Filter": [],
        }

        respuesta = http_json("POST", url, json=cuerpo)
        nuevas = aplanar(respuesta, periodo)
        filas.extend(nuevas)

        log(f"   {metrica} {inicio} a {fin}: {len(nuevas)} filas")

    if not filas:
        raise ValueError(f"XM no devolvió datos para la métrica {metrica}")

    guardar_bronce(
        pd.DataFrame(filas),
        nombre,
        fuente="XM",
        origen=f"{url} MetricId={metrica}",
    )


def extraer_lista(
    metrica: str,
    entidad: str,
    nombre: str,
    forzar: bool = False,
) -> None:
    """Descarga una lista de entidades de XM y la guarda en Bronze."""

    if ya_existe(nombre, forzar):
        return

    url = config.XM_URL.format(periodo="lists")

    cuerpo = {
        "MetricId": metrica,
        "Entity": entidad,
        "StartDate": str(config.FECHA_FIN),
        "EndDate": str(config.FECHA_FIN),
        "Filter": [],
    }

    respuesta = http_json("POST", url, json=cuerpo)
    filas = aplanar(respuesta, "lists")

    if not filas:
        raise ValueError(
            f"XM devolvió un catálogo vacío o con estructura inesperada: {metrica}"
        )

    log(f"   {metrica}: {len(filas)} registros")

    guardar_bronce(
        pd.DataFrame(filas),
        nombre,
        fuente="XM",
        origen=f"{url} MetricId={metrica}",
    )


def extraer(forzar: bool = False) -> None:
    """Descarga las métricas y listas XM definidas en config.py."""

    log("XM - API REST del mercado eléctrico")

    for metrica, entidad, periodo, nombre, desde in config.XM_METRICAS:
        log(f"Extrayendo {nombre} desde {desde}...")

        extraer_metrica(
            metrica,
            entidad,
            periodo,
            nombre,
            desde,
            forzar,
        )

    for metrica, entidad, nombre in config.XM_LISTAS:
        log(f"Extrayendo catálogo {nombre}...")

        extraer_lista(
            metrica,
            entidad,
            nombre,
            forzar,
        )

if __name__ == "__main__":
    import sys

    extraer(forzar="--forzar" in sys.argv)