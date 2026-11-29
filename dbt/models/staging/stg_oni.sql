{{ config(materialized='view') }}

select
    make_date(
        cast("YR" as integer),
        list_position(
            ['DJF','JFM','FMA','MAM','AMJ','MJJ','JJA','JAS','ASO','SON','OND','NDJ'],
            "SEAS"
        ),
        1
    ) as mes,
    try_cast("ANOM" as double) as oni,
    case
        when try_cast("ANOM" as double) >= 0.5 then 'El Niño'
        when try_cast("ANOM" as double) <= -0.5 then 'La Niña'
        else 'Neutral'
    end as fase_enso
from {{ source('bronce', 'noaa_oni') }}
