{{ config(materialized='view') }}

with por_hora as (
    unpivot (
        select "Date", code, columns('^Hour')
        from {{ source('bronce', 'xm_generacion') }}
    )
    on columns('^Hour') into name hora value kwh
),
tipos as (
    select distinct
        "Code" as code,
        upper("Type") as tipo
    from {{ source('bronce', 'xm_recursos') }}
)
select
    cast(g."Date" as date) as fecha,
    coalesce(t.tipo, 'OTRO') as tipo,
    sum(try_cast(g.kwh as double)) as energia_kwh
from por_hora g
left join tipos t on g.code = t.code
group by all
