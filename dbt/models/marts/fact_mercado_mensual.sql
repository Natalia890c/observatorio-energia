{{ config(materialized='table') }}

with precios_mensuales as (
    select
        cast(date_trunc('month', fecha) as date) as mes,
        avg(precio_bolsa_cop_kwh) as precio_bolsa_promedio,
        avg(precio_contrato_cop_kwh) as precio_contrato_promedio,
        count(precio_bolsa_cop_kwh) as registros_bolsa,
        count(precio_contrato_cop_kwh) as registros_contrato
    from {{ ref('stg_precios_diarios') }}
    group by 1
)

select
    mes,
    round(precio_bolsa_promedio, 2) as precio_bolsa_promedio_cop_kwh,
    round(precio_contrato_promedio, 2) as precio_contrato_promedio_cop_kwh,
    round(precio_bolsa_promedio - precio_contrato_promedio, 2)
        as brecha_precio_cop_kwh,
    round(
        100.0 * (precio_bolsa_promedio - precio_contrato_promedio)
        / nullif(precio_contrato_promedio, 0),
        2
    ) as brecha_porcentual,
    registros_bolsa,
    registros_contrato
from precios_mensuales
