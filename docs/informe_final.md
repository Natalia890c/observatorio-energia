# Informe final: energía, clima y decisiones para EnerAndes

**Proyecto Integrado IV – Integración de Información**<br>
**IU Digital de Antioquia – 2026-2**<br>
**Integrantes:** Natalia Castro Ospino y Oscar Márquez Arrieta<br>
**Fecha:** noviembre de 2026


## Resumen ejecutivo

El análisis muestra que las compras de energía de EnerAndes pueden verse afectadas por cambios en los precios de bolsa y en las condiciones del sistema eléctrico. En los datos, los aportes hídricos bajos coinciden con precios más altos; durante 2026 también aumentó la participación de generación térmica. Para las ventas de 2023, comprar en bolsa la misma energía que se compró por contrato habría costado cerca de **158.328 millones de COP adicionales**.

Estos resultados sirven para planear y hacer seguimiento, pero no son una predicción segura. El clima no es el único factor que influye en el precio y algunos datos de 2026 todavía deben revisarse. Por eso, recomendamos monitorear los aportes, revisar la cobertura de contratos antes de los periodos secos y validar las cifras antes de tomar decisiones comerciales.

## 1. Contexto

EnerAndes necesita entender qué puede hacer variar el costo de la energía que compra. En Colombia, una parte importante de la generación depende del agua disponible. Cuando bajan los aportes hídricos, puede cambiar la mezcla de generación y el precio de bolsa.

Para estudiar el tema integramos datos de XM, IDEAM, NOAA, EPM y las ventas de EnerAndes. El dashboard de Power BI organiza los resultados en seis preguntas: riesgo hídrico, clima y precio, generación, demanda, impacto en el negocio y comparación de precios por fase ENSO. También tiene una página adicional con una pregunta propia del equipo.

El propósito no es asegurar que El Niño cause por sí solo un precio determinado. Buscamos encontrar relaciones en los datos que puedan servir como señales para revisar las compras y preparar escenarios.

## 2. Arquitectura del proyecto

El pipeline organiza la información en tres capas. Bronce conserva los datos recibidos; Plata los limpia y valida; Oro los prepara para el análisis. Power BI consulta las tablas de Oro exportadas en Parquet.

```text
XM, IDEAM, NOAA, EPM y EnerAndes
                 |
                 v
Bronce: datos originales en Parquet
                 |
                 v
Plata: datos normalizados, validados y con cuarentenas
                 |
                 v
Oro: modelos analíticos con dbt y DuckDB
                 |
                 v
Power BI, Streamlit y consultas SQL
```

GitHub Actions ejecuta el pipeline de forma programada, manualmente o al abrir un pull request hacia `main`. El flujo extrae los datos, genera Plata, ejecuta `dbt build` y `pytest`, exporta las tablas de Oro y las publica como artefacto descargable. El artefacto `capa-oro` se conserva durante siete días.


## 3. Calidad de los datos

Se revisaron fechas, campos requeridos, tipos numéricos, rangos, duplicados y consistencia. Los registros que no se podían corregir de forma segura se conservaron en cuarentena; no se inventaron valores para completar información faltante.

| Fuente | Resultado de la limpieza y controles |
|---|---|
| XM | Se desplegaron las series horarias. Se excluyeron las horas vacías de generación sin convertirlas en cero. Dos filas con un código de recurso conflictivo se enviaron a cuarentena. |
| IDEAM | Se validaron fechas, estaciones, coordenadas, precipitación y temperaturas. El reporte registra 29.804 filas de precipitación y 17.349 de temperatura; no hubo filas en cuarentena. |
| NOAA (ONI) | Se transformaron las temporadas trimestrales a meses y se validaron fechas y fases ENSO. Se conservaron 921 registros sin cuarentena. |
| EPM | Se normalizaron meses, años y tarifas, y se eliminaron duplicados exactos. El reporte registra 3.612 filas en Plata y una en cuarentena. |
| EnerAndes | De 4.184 filas de Bronce, quedaron 4.007 en Plata y 45 en cuarentena. Se revisaron duplicados, categorías, unidades y campos incompletos. Los valores facturados vacíos se conservaron como nulos. |

En total, las transformaciones y las pruebas de dbt ayudan a detectar datos incompletos, duplicados y problemas en las relaciones entre tablas antes de consultar el dashboard.


## 4. Hallazgos

### Pregunta 1. ¿Cómo están los embalses frente a los periodos anteriores?

**Hallazgo.** En los meses disponibles de 2026, los embalses estuvieron en mejores niveles que durante los dos episodios anteriores comparados.

**Evidencia.** En el tramo septiembre de 2015–abril de 2016, el promedio fue **55,8 %** y el mínimo **40,1 %**. Entre octubre de 2023 y abril de 2024, el promedio fue **57,3 %** y el mínimo **30,7 %**. De enero a septiembre de 2026, el promedio fue **73,2 %**; el mínimo fue **62,8 % en abril** y en septiembre el nivel fue **78,4 %**.

**Qué significa para EnerAndes.** Los niveles de 2026 son una señal más favorable en esos periodos, pero no garantizan precios bajos ni eliminan el riesgo de una temporada seca. Conviene seguir los embalses y los aportes hídricos.

![Pregunta 1:](evidencias/Pregunta1.png)

### Pregunta 2. ¿Cómo se relacionan el clima y el precio de bolsa?

**Hallazgo.** En los meses analizados, los aportes bajos coincidieron con precios más altos. El ONI también se relacionó con el precio, con su correlación más alta cuando se compara el ONI del mes anterior con el precio del mes siguiente.

**Evidencia.** En 45 meses con precio disponible, desde enero de 2023 hasta septiembre de 2026, la correlación entre aportes y precio fue **−0,68 en el mismo mes**. Para el ONI, la correlación fue aproximadamente **0,42 con un mes de rezago**. En octubre de 2023 el precio de bolsa fue de **1.023,57 COP/kWh**; en octubre de 2024 llegó a **1.553,09 COP/kWh**.

**Qué significa para EnerAndes.** Los aportes pueden servir para seguir de cerca la situación hídrica, mientras que el ONI ayuda a observar el contexto climático. Ninguna de estas variables permite predecir por sí sola el precio. La página de Power BI muestra el ONI y el precio; la relación con aportes se calculó con la tabla mensual de Oro.

![Pregunta 2:](evidencias/Pregunta2.png)

### Pregunta 3. ¿Cómo cambió la mezcla de generación?

**Hallazgo.** Entre enero y septiembre de 2026 bajó la participación hidráulica y subió la térmica.

**Evidencia.** La generación hidráulica pasó de **80,7 % en enero a 58,5 % en septiembre**. La térmica aumentó de **11,6 % a 32,3 %**, casi tres veces su participación de enero.

**Qué significa para EnerAndes.** El cambio muestra que la mezcla de generación fue distinta al avanzar el año. En los mismos meses también aumentaron algunos precios de bolsa, pero estos datos por sí solos no prueban que la generación térmica haya causado el aumento. Otros factores del sistema pueden influir.

![Pregunta 2:](evidencias/Pregunta3.png)

### Pregunta 4. ¿A qué hora se presentó la mayor demanda?

**Hallazgo.** En los registros horarios disponibles, el promedio de demanda más alto fue a las **20:00** y el más bajo a las **04:00**.

**Evidencia.** El promedio del campo de demanda fue aproximadamente **11,42 millones a las 20:00** y **8,50 millones a las 04:00**. Si esos valores de la fuente están en kWh, equivalen a **11.424 MWh** y **8.504 MWh**, respectivamente. El precio promedio en esos horarios fue **694,56 COP/kWh** y **434,62 COP/kWh**.

**Qué significa para EnerAndes.** La hora con mayor demanda coincidió con un precio promedio mayor en estos datos. Puede ser útil revisar los horarios de compra, aunque la demanda no es el único factor que determina el precio.

![Pregunta 4:](evidencias/Pregunta4.png)

### Pregunta 5. ¿Cuánto habría cambiado el costo de 2023 al comprar en bolsa?

**Hallazgo.** Para la energía que EnerAndes compró por contrato en 2023, valorarla a precio de bolsa habría costado cerca de **158.328 millones de COP adicionales**.

**Evidencia.** Con el mismo volumen de energía contratado, el costo calculado a precio de contrato fue aproximadamente **157.610 millones de COP**; a precio de bolsa habría sido cerca de **315.937 millones de COP**. Octubre fue el mes con mayor diferencia: alrededor de **35.272 millones de COP**, y el precio de bolsa fue unas **3,6 veces** el precio de contrato. Abril fue el único mes de 2023 en que el precio de bolsa fue menor que el de contrato.

En los registros de ventas de enero de 2023 a septiembre de 2026, cerca del **22,2 %** de la energía aparece como comprada en bolsa. En la tabla de Power BI, Medellín representa alrededor del **44,2 %** de la energía y el segmento residencial cerca del **43,1 %**. Como cálculo adicional sobre las compras en bolsa, Medellín concentra aproximadamente el **44,1 %** del sobrecosto estimado y el segmento residencial el **43,1 %**.

**Qué significa para EnerAndes.** El cálculo de 2023 muestra por qué puede ser importante revisar la cobertura de contratos antes de los periodos de precios altos. La cifra es una comparación estimada con precios mensuales de XM, no una factura ni un ahorro garantizado. La tabla de Power BI muestra energía por municipio y segmento; el porcentaje de sobrecosto se calculó aparte usando las ventas y la diferencia entre precios.

![Pregunta 5:](evidencias/Pregunta5.png)

### Pregunta 6. ¿Cómo cambia el precio promedio por fase ENSO?

**Hallazgo.** En los meses disponibles, el precio promedio fue mayor durante El Niño que durante La Niña.

**Evidencia.** El promedio mensual fue de **673,23 COP/kWh durante El Niño** y **264,68 COP/kWh durante La Niña**, una diferencia de aproximadamente **2,5 veces**. La comparación contiene 16 meses con precio durante El Niño y solo 4 durante La Niña.

**Qué significa para EnerAndes.** La diferencia sugiere que conviene incluir escenarios climáticos en la planeación. La cantidad desigual de meses y la influencia de otros factores limitan la comparación; no se debe interpretar como una regla que garantice el precio futuro.

![Pregunta 6:](evidencias/Pregunta6.png)

### Análisis adicional del equipo. ¿La generación térmica y el precio subieron juntos?

**Hallazgo.** En los nueve meses de 2026 disponibles para la página de dispersión, el precio y la participación térmica aumentaron juntos.

**Evidencia.** Entre enero y septiembre de 2026, la participación térmica pasó de **11,6 % a 32,3 %** y el precio mensual de bolsa pasó de **214,03 a 690,09 COP/kWh**, con un máximo de **946,66 COP/kWh en agosto**. La correlación entre precio y participación térmica en esos nueve meses fue aproximadamente **0,92**.

**Qué significa para EnerAndes.** La gráfica permite observar que ambas variables se movieron en la misma dirección en ese periodo. Son solo nueve meses y el resultado no demuestra que la generación térmica haya causado los precios. Además, los embalses subieron desde su mínimo de abril mientras el precio también aumentó, así que no se observa una relación simple en la que menos embalse siempre signifique más precio.

![Pregunta:](evidencias/PreguntadelEquipo.png)

## 5. Recomendaciones

1. **Revisar la cobertura de contratos antes de los periodos secos.** En 2023, el costo estimado a precio de bolsa para la energía contratada habría sido unos **158.328 millones de COP mayor** que a precio de contrato. La empresa puede usar este valor para evaluar escenarios, no como ahorro garantizado.
2. **Hacer seguimiento frecuente a los aportes hídricos.** La correlación observada con el precio fue **−0,68 en el mismo mes**. Se recomienda revisar los aportes junto con embalses, ONI y precios actualizados.
3. **Priorizar el análisis de Medellín y del segmento residencial.** En los registros analizados representaron, respectivamente, cerca del **44,1 %** y **43,1 %** del sobrecosto estimado de las compras en bolsa.
4. **Revisar los costos por hora.** La demanda y el precio promedio fueron mayores a las 20:00 que a las 04:00 en los datos disponibles. La empresa puede usar esta diferencia para identificar horarios de mayor exposición.
5. **Validar los datos nuevos antes de actualizar las decisiones.** Los precios de contrato de algunos meses de 2026 presentan valores atípicos; deben revisarse antes de usarlos para estimar costos de ese año.

## 6. Limitaciones

- Los datos de mercado y ventas llegan hasta septiembre de 2026; no representan el año completo.
- La comparación de fases ENSO incluye cuatro meses con precio durante La Niña, por lo que su promedio puede cambiar al incorporar más datos.
- Correlación significa que dos variables se movieron de forma relacionada; no demuestra que una causó la otra.
- La comparación de costos de 2023 es un escenario calculado con el mismo volumen y precios mensuales de bolsa y contrato. No reemplaza una revisión de facturas ni de contratos reales.
- Los precios de contrato de abril y junio de 2026 aparecen como **11,04** y **0,04 COP/kWh** en la tabla de Oro, valores muy distintos a los meses cercanos. Por eso no se usaron para una recomendación de costos de 2026.
- La visual de demanda de Power BI está configurada como promedio, pero el eje presenta valores de varios millones aunque el campo se llama `demanda_mwh`. Debe confirmarse la unidad de origen de XM; la conversión del texto a MWh supone que los valores de la fuente están en kWh.
- La captura de demanda mostrará la escala original del modelo. Si se confirma que la fuente está en kWh, se recomienda dividir por 1.000 en el modelo o crear una medida en MWh para que la unidad y el eje sean claros.
- Los porcentajes de Medellín y del segmento residencial dependen del periodo y de si se calcula participación de energía o participación del sobrecosto. En este informe se indica cuál de las dos medidas se está usando.

## Conclusión

Los datos muestran señales que EnerAndes puede tener en cuenta: los aportes bajos coincidieron con precios más altos; durante 2026 aumentó la generación térmica; y, en la comparación de 2023, la compra en bolsa habría sido más costosa que la compra por contrato para el mismo volumen contratado.

La principal utilidad del análisis es ayudar a preparar preguntas y escenarios para la planeación. Se recomienda monitorear los indicadores, verificar las cifras más recientes y revisar los contratos antes de los meses de mayor riesgo. Las conclusiones deben actualizarse cuando haya nuevos datos y no deben tomarse como una predicción segura del precio.

## Fuentes de información

- XM: precios, demanda, generación, embalses y aportes.
- IDEAM: precipitación y temperatura.
- NOAA: índice ONI y fase ENSO.
- EPM: tarifas históricas.
- EnerAndes: ventas mensuales de 2023 a 2026.
- Tablas de Oro del proyecto en `data/gold/` y visualizaciones del archivo `dashboard/observatorio.pbix`.
