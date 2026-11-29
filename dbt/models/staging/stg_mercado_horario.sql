{{ config(materialized='view') }}

with precio as (
    unpivot (
        select "Date", columns('^Hour')
        from {{ source('bronce', 'xm_precio_bolsa') }}
    )
    on columns('^Hour') into name hora value precio
),
demanda as (
    unpivot (
        select "Date", columns('^Hour')
        from {{ source('bronce', 'xm_demanda') }}
    )
    on columns('^Hour') into name hora value demanda
)
select
    cast(p."Date" as date) as fecha,
    cast(substr(p.hora, 5, 2) as integer) - 1 as hora,
    try_cast(p.precio as double) as precio_cop_kwh,
    try_cast(d.demanda as double) as demanda_kwh
from precio p
inner join demanda d
    on p."Date" = d."Date"
   and p.hora = d.hora
