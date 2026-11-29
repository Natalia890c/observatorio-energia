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
),
hidrologia_mensual as (
    select
        cast(date_trunc('month', fecha) as date) as mes,
        avg(embalses_pct) as embalses_pct,
        avg(aportes_pct) as aportes_pct
    from {{ ref('stg_hidrologia_diaria') }}
    group by 1
),
oni_mensual as (
    select
        cast(date_trunc('month', mes) as date) as mes,
        oni,
        fase_enso
    from {{ ref('stg_oni') }}
),
meses as (
    select mes from precios_mensuales
    union
    select mes from hidrologia_mensual
)

select
    cast(strftime(m.mes, '%Y%m') as integer) as mes_id,
    m.mes,
    round(p.precio_bolsa_promedio, 2) as precio_bolsa_cop_kwh,
    round(p.precio_contrato_promedio, 2) as precio_contrato_cop_kwh,
    round(p.precio_bolsa_promedio, 2) as precio_bolsa_promedio_cop_kwh,
    round(p.precio_contrato_promedio, 2) as precio_contrato_promedio_cop_kwh,
    round(p.precio_bolsa_promedio - p.precio_contrato_promedio, 2)
        as brecha_precio_cop_kwh,
    round(
        100.0 * (p.precio_bolsa_promedio - p.precio_contrato_promedio)
        / nullif(p.precio_contrato_promedio, 0),
        2
    ) as brecha_porcentual,
    p.registros_bolsa,
    p.registros_contrato,
    round(h.embalses_pct, 2) as embalses_pct,
    round(h.aportes_pct, 2) as aportes_pct,
    o.oni,
    o.fase_enso
from meses m
left join precios_mensuales p using (mes)
left join hidrologia_mensual h using (mes)
left join oni_mensual o using (mes)
