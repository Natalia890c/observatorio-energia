# Observatorio de Energía y Clima

![pipeline](https://github.com/Natalia890c/observatorio-energia/actions/workflows/pipeline.yml/badge.svg)

> Proyecto Integrado IV – Integración de Información · IU Digital de Antioquia · 2026-2

## Integrantes y roles

| Nombre | Usuario GitHub | Rol |
|---|---|---|
| Natalia Castro Ospino | [@Natalia890c](https://github.com/Natalia890c) | Líder técnica, Data Engineer y Analytics Engineer |
| Oscar Márquez Arrieta | [@OscarLMAR](https://github.com/OscarLMAR) | Data Quality Analyst, BI Analyst y Storyteller |

## Objetivo

Integrar y preparar datos del mercado eléctrico, el clima y las ventas de EnerAndes para analizar cómo las condiciones hidrológicas y el fenómeno de El Niño se relacionan con los precios, la generación y los costos de compra de energía en Colombia. El análisis combina información histórica con datos disponibles para 2026 y apoya la identificación de riesgos para la operación de EnerAndes.

## Arquitectura

```text
XM, IDEAM, NOAA, EPM y EnerAndes
             |
             v
BRONCE: respuestas y archivos originales en Parquet con linaje
             |
             v
PLATA: tipos y nombres normalizados, reglas de calidad y cuarentenas
             |
             v
ORO: modelos dimensionales y analíticos con dbt sobre DuckDB
             |
             v
Consumo: consultas SQL, Streamlit y Power BI
```

| Capa | Propósito | Herramientas y salidas |
|---|---|---|
| Bronce | Conservar los datos recibidos y su procedencia. | Python, APIs y archivos Parquet en `data/bronze/`. |
| Plata | Normalizar y validar los datos; separar los registros que requieren revisión. | Pandas, Pandera y Parquet en `data/silver/`. |
| Oro | Construir tablas analíticas para mercado, generación, ventas y dimensiones. | dbt, DuckDB y Parquet en `data/gold/`. |
| Consumo | Consultar y visualizar los resultados. | SQL, Streamlit y Power BI. |

El esquema y las relaciones de la capa Oro se describen en
[`docs/modelo_dimensional.md`](docs/modelo_dimensional.md).

## Fuentes de datos

| Fuente | Datos y método de extracción | Archivos de bronce |
|---|---|---|
| XM – Sinergox | API REST; precio y demanda horarios, generación por recurso, embalses, precios diarios, aportes y catálogo de recursos. | `xm_precio_bolsa`, `xm_demanda`, `xm_generacion`, `xm_embalses`, `xm_precio_bolsa_diario`, `xm_precio_contrato`, `xm_aportes`, `xm_aportes_media`, `xm_recursos`. |
| IDEAM – datos.gov.co | API Socrata/SoQL; precipitación y temperatura diarias por estación en Antioquia. | `ideam_precipitacion_diaria`, `ideam_temperatura_diaria`. |
| NOAA – índice ONI | Archivo público de temporadas ENSO y anomalías oceánicas. | `noaa_oni`. |
| EnerAndes | Excel interno con ventas mensuales de 2023 a 2026. | `enerandes_ventas_2023` a `enerandes_ventas_2026`. |
| EPM – tarifas históricas | API Socrata de datos.gov.co; tarifas publicadas para 2016–2021. | `epm_tarifas_historicas`. |

La configuración consulta embalses de XM desde 2015, precios y aportes de XM
desde 2023, series horarias de XM desde 2024, IDEAM desde 2025, ventas de
EnerAndes de 2023 a 2026 y tarifas históricas de EPM de 2016 a 2021. El rango
activo se configura en `src/config.py`.

## Cómo ejecutar

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.pipeline                  # extrae los datos a Bronze
python -m src.transformar               # genera Silver y ejecuta dbt build
python -m src.exportar_oro              # exporta las tablas Gold a Parquet
python -m pytest -v                     # ejecuta las pruebas de Python
streamlit run dashboard/app.py          # abre el dashboard local
```

`python -m src.pipeline` extrae las fuentes externas y usa el Excel incluido en
`data/insumos/ventas_enerandes_2023_2026.xlsx`. Se requiere conexión a internet.
Los archivos que ya existen se omiten; para volver a descargarlos se puede usar
`python -m src.pipeline --forzar`.

`python -m src.transformar` genera las tablas de Plata y ejecuta `dbt build`.
Si solo se necesita actualizar Plata, se puede ejecutar
`python -m src.transformar --sin-dbt` y luego
`dbt build --project-dir dbt --profiles-dir dbt`.

### Limpieza de EnerAndes (capa plata)

Después de extraer las cuatro hojas a `data/bronze/`, ejecute `python -m src.silver.enerandes`.
El proceso detecta los encabezados aunque haya títulos o notas previas, estandariza las
fechas mensuales de 2023-2026, convierte MWh a kWh y normaliza los municipios, segmentos
y modalidades. Consolida las ventas en `data/silver/enerandes_ventas.parquet`.
Las filas con datos requeridos ausentes, valores negativos, unidades o categorías no
reconocidas, o claves duplicadas con medidas en conflicto quedan en
`data/silver/enerandes_cuarentena.parquet`, con el motivo, número de fila y contenido
original para su revisión. Los duplicados equivalentes se consolidan; un valor de
facturación vacío se conserva como nulo porque no se puede inferir. El reporte de
conteos por año se escribe en `docs/reporte_calidad_enerandes.md`.

El perfil de calidad de los archivos Parquet locales, con conteos de filas, tipos, nulos, duplicados, rangos temporales y hallazgos, está en [`docs/perfilamiento.md`](docs/perfilamiento.md).

## Calidad de datos

Las transformaciones de `src/transformar.py` aplican reglas específicas a cada
fuente. Pandera valida esquemas, tipos, campos requeridos, rangos y consistencia;
los registros que no se pueden corregir se conservan en cuarentena cuando aplica.
Entre las reglas se incluyen fechas y valores numéricos válidos, unicidad de
claves, conversión de unidades, tratamiento de duplicados y coherencia de las
variables meteorológicas. Las horas vacías de generación no se imputan como cero.

El informe [`docs/reporte_calidad.md`](docs/reporte_calidad.md) documenta al menos
15 reglas para cada una de las cinco fuentes y presenta los problemas,
tratamientos, conteos y cuarentenas. Por ejemplo, EnerAndes conserva 4.007 filas
en Plata y 45 en cuarentena; los valores no se inventan para completar campos
vacíos. El detalle por año está en
[`docs/reporte_calidad_enerandes.md`](docs/reporte_calidad_enerandes.md).

En Oro, dbt prueba unicidad y valores no nulos en las llaves, relaciones entre
hechos y dimensiones, y unicidad de los granos de las tablas. La automatización
de GitHub Actions ejecuta extracción, transformación, `dbt build`, `pytest` y
exportación de Parquet. Para validación local, ejecute `python -m pytest -v` y
`dbt build --project-dir dbt --profiles-dir dbt`.

### Tratamiento de tarifas históricas de EPM

Se incorpora el dataset [Histórico de Tarifas de Energía Eléctrica – EPM (2016-2021)](https://www.datos.gov.co/d/sfcd-b3ey), publicado por Empresas Públicas de Medellín en datos.gov.co. Contiene tarifas del mercado regulado según año, mes, nivel, tipo de tarifa y modalidad de consumo. Se usará como referencia histórica para contextualizar los costos de energía en Antioquia frente a los precios de XM y las ventas de EnerAndes. Su cobertura publicada llega hasta 2021, por lo que no representa tarifas vigentes para el periodo de análisis de 2024-2026. El extractor guarda las filas recibidas sin limpiarlas ni transformarlas.

Para la limpieza de EPM en plata se convierten los años, meses y tarifas a tipos
adecuados, se quitan las filas repetidas y se envían a cuarentena las filas
incompletas o inválidas. Los valores negativos de restricciones se conservan
porque no se deben cambiar sin evidencia de que sean errores.

## Dashboard

El proyecto incluye un dashboard en Streamlit y un informe de Power BI:

- **Streamlit:** ejecutar `streamlit run dashboard/app.py`. Presenta análisis de
  riesgo hídrico, clima y precio, generación, demanda e impacto en las compras.
  La aplicación corre localmente; el enlace `localhost` no es público.
- **Power BI Desktop:** abrir [`dashboard/observatorio.pbix`](dashboard/observatorio.pbix).
  El modelo utiliza las tablas de Oro exportadas en `data/gold/`.

Los directorios `data/bronze/`, `data/silver/` y `data/gold/`, así como la base
DuckDB, están excluidos de Git. Para actualizar los datos localmente, ejecute
el pipeline y `python -m src.exportar_oro`. También se pueden descargar las
tablas publicadas como el artefacto `capa-oro` de GitHub Actions; el workflow
las conserva durante siete días.

## Hallazgos principales

Los siguientes resultados corresponden al periodo y los datos disponibles para
el análisis presentado. Son asociaciones observadas; no demuestran causalidad.

1. **Riesgo hídrico:** los mínimos de embalses reportados fueron 40,1 % en abril
   de 2016 y 30,7 % en abril de 2024. En 2026 el mínimo fue 62,8 % en abril y
   en septiembre el nivel llegó a 78,4 %. El nivel de 2026 fue mayor en esos
   cortes, pero la próxima temporada seca sigue siendo un periodo para vigilar.
2. **Clima y precio:** los aportes presentan una correlación de −0,68 con el
   precio en el mismo mes; el ONI muestra una correlación de 0,42 con un mes de
   rezago. Los datos muestran precios superiores a 1.000 COP/kWh en octubre de
   2023 y a 1.500 COP/kWh en octubre de 2024.
3. **Generación:** entre enero y septiembre de 2026, la participación
   hidráulica bajó de 80,7 % a 58,5 %, mientras la térmica subió de 11,6 % a
   32,3 %.
4. **Demanda:** la hora de mayor demanda promedio fue alrededor de las 19:00:
   692 MWh, frente a 435 MWh a las 03:00.
5. **Impacto en el negocio:** para las ventas de 2023 analizadas, comprar en
   bolsa en vez de contrato habría costado aproximadamente 158.333 millones de
   COP adicionales. En septiembre y octubre el costo estimado en bolsa superó
   tres veces el costo por contrato.
6. **Pregunta del equipo:** el gráfico de dispersión compara embalses, precio
   de bolsa y participación térmica por mes. Permite explorar si los meses con
   menor nivel de embalses coinciden con más generación térmica y precios
   mayores; se debe interpretar como relación, no como prueba de causa.

Los hallazgos pueden cambiar al actualizar los datos o los periodos de consulta.

## Estructura del repositorio

```
observatorio-energia/
├── data/
│   ├── insumos/     # archivo Excel de EnerAndes
│   ├── bronze/      # datos originales; generados localmente
│   ├── silver/      # datos limpiados y cuarentenas
│   ├── gold/        # Parquet para análisis y dashboards
│   └── sample/      # muestras CSV para inspección
├── dashboard/       # app.py, datos.py e informe Power BI
├── dbt/             # modelos, fuentes y pruebas de la capa Oro
├── docs/            # perfilamiento, calidad, modelo y evidencias
├── consultas/       # consultas SQL de análisis
├── src/
│   ├── extract/     # extracción de las fuentes
│   ├── silver/      # limpieza y transformación
│   └── quality/     # esquemas de validación
├── tests/           # pruebas de Python
├── requirements.txt
└── README.md
```

Las muestras CSV están versionadas en `data/sample/` para inspección. Los
Parquet completos se generan localmente; para reconstruirlos desde cero,
instale `requirements.txt` y ejecute los comandos de extracción y transformación
descritos arriba.

Natalia Castro Ospino: [Link al video](https://drive.google.com/file/d/1t1kE_6Q2EJQ34p0MpEHuqUvkG6-gnkyC/view?usp=drivesdk)

## Capturas de evidencia
Las evidencias de la ejecución del pipeline y de las pruebas automáticas se
encuentran en [`docs/evidencias/`](docs/evidencias/).

## 🤖 Uso de IA

Se utilizó ChatGPT como herramienta de apoyo para analizar mensajes de error y
organizar tareas técnicas. Las modificaciones se verificaron mediante pruebas
y ejecuciones en el entorno local.

## Consultas analíticas – Capa Gold

Las consultas SQL se encuentran en `consultas/oro/` y utilizan los modelos dimensionales construidos con dbt y DuckDB.

### 1. Precio de bolsa y demanda mensual

Archivo: `consultas/oro/01_precio_demanda_mensual.sql`

Calcula el precio promedio de bolsa, la demanda promedio y la cantidad de observaciones por mes.

**Resultados observados:**

| Mes | Precio promedio | Demanda promedio | Registros |
|---|---:|---:|---:|
| Enero 2024 | 558,72 | 9.202.503,60 | 744 |
| Febrero 2024 | 568,71 | 9.307.901,93 | 696 |
| Marzo 2024 | 622,77 | 9.500.107,29 | 744 |
| Abril 2024 | 748,66 | 9.372.401,31 | 720 |
| Mayo 2024 | 291,55 | 9.243.697,64 | 744 |

En los primeros cinco meses de 2024 se observa variabilidad en el precio promedio de bolsa, mientras que la demanda promedio presenta valores relativamente cercanos.

### 2. Generación eléctrica por fuente de energía

Archivo: `consultas/oro/02_generacion_por_fuente.sql`

Agrupa la generación por fuente energética y calcula la generación acumulada y el número de registros.

**Principales resultados:**

| Fuente | Generación acumulada |
|---|---:|
| AGUA | 170.122.100.000 aprox. |
| GAS | 25.837.730.000 aprox. |
| CARBON | 18.457.590.000 aprox. |
| RAD SOLAR | 13.000.320.000 aprox. |
| BAGAZO | 2.435.259.000 aprox. |

AGUA presenta la mayor generación acumulada en los datos consultados, seguida de GAS y CARBON. Los registros sin clasificación se conservan bajo la categoría «Sin clasificar».

### 3. Ventas por municipio, segmento y tipo de compra

Archivo: `consultas/oro/03_ventas_municipio_segmento.sql`

Agrupa la energía comercializada, el valor económico y los clientes reportados por municipio, segmento y modalidad de compra.

**Principales resultados:**

| Municipio | Segmento ID | Tipo de compra | Energía (kWh) | Valor (COP) |
|---|---:|---|---:|---:|
| 05001 | 4 | Contrato | 418.620.429 | 412.895.700.000 aprox. |
| 05001 | 2 | Contrato | 318.309.694 | 295.443.000.000 aprox. |
| 05001 | 1 | Contrato | 228.546.894 | 260.690.800.000 aprox. |
| 05001 | 4 | Bolsa | 117.494.391 | 116.368.900.000 aprox. |
| 05088 | 4 | Contrato | 105.056.354 | 103.984.200.000 aprox. |

El municipio 05001 concentra los primeros cuatro resultados del listado ordenado por valor económico. Los clientes corresponden a cantidades reportadas y acumuladas, no necesariamente a personas únicas.

### Ejecución de consultas

Las consultas se ejecutan sobre la base DuckDB generada por dbt en `data/observatorio.duckdb`. Primero se construye la capa Gold:

```powershell
dbt build --project-dir dbt --profiles-dir dbt
```

Posteriormente se pueden ejecutar los archivos SQL desde DuckDB.

### Documentación del modelo

- [Modelo dimensional](docs/modelo_dimensional.md).
- [Diccionario de datos](docs/diccionario_datos.md).
- [Reporte de calidad](docs/reporte_calidad.md).
