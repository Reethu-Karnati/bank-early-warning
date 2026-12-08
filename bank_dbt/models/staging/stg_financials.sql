select
    cast(CERT as varchar) || '_' || cast(REPDTE as varchar)  as bank_quarter_id,
    cast(CERT as integer)                                    as cert,
    strptime(cast(REPDTE as varchar), '%Y%m%d')::date        as report_date,
    ASSET   * 1000                                           as total_assets_usd,
    DEP     * 1000                                           as total_deposits_usd,
    NCLNLS  * 1000                                           as noncurrent_loans_usd,
    ORE     * 1000                                           as repossessed_property_usd,
    RBCT1J  * 1000                                           as tier1_capital_usd,
    LNATRES * 1000                                           as loan_loss_reserves_usd,
    NCGTYPAR * 1000                                          as guaranteed_noncurrent_loans_usd,
    NCLNLSR                                                  as noncurrent_loans_pct
from {{ source('fdic', 'raw_financials') }}