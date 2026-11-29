{{ config(materialized='table') }}

with por_mes as (
    select
        cast(date_trunc('month', fecha) as date) as mes,
        tipo,
        sum(energia_kwh) / 1e6 as energia_gwh
    from {{ ref('stg_generacion_diaria') }}
    group by all
)

select
    mes,
    tipo,
    round(energia_gwh, 1) as energia_gwh,
    round(
        energia_gwh / sum(energia_gwh) over (partition by mes) * 100,
        1
    ) as participacion_pct
from por_mes
