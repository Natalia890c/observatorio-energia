{{ config(materialized='view') }}

select
    cast(b."Date" as date) as fecha,
    try_cast(b."Value" as double) as precio_bolsa_cop_kwh,
    try_cast(c."Value" as double) as precio_contrato_cop_kwh
from {{ source('bronce', 'xm_precio_bolsa_diario') }} b
left join {{ source('bronce', 'xm_precio_contrato') }} c
    on b."Date" = c."Date"
