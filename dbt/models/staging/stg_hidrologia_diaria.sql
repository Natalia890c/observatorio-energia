{{ config(materialized='view') }}

select
    cast(e."Date" as date) as fecha,
    try_cast(e."Value" as double) * 100 as embalses_pct,
    try_cast(a."Value" as double)
        / nullif(try_cast(m."Value" as double), 0) * 100 as aportes_pct
from {{ source('bronce', 'xm_embalses') }} e
left join {{ source('bronce', 'xm_aportes') }} a
    on e."Date" = a."Date"
left join {{ source('bronce', 'xm_aportes_media') }} m
    on e."Date" = m."Date"
