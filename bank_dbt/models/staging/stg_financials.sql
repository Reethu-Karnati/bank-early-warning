select
    cast(CERT as varchar) || '_' || cast(REPDTE as varchar)  as bank_quarter_id,
    cast(CERT as integer)                                    as cert,
    strptime(cast(REPDTE as varchar), '%Y%m%d')::date        as report_date,
    ASSET * 1000                                             as total_assets_usd,
    DEP * 1000                                               as total_deposits_usd
from {{ source('fdic', 'raw_financials') }}