with base as (
    select
        *,
        max(total_deposits_usd) over (
            partition by cert order by report_date
            rows between unbounded preceding and current row
        ) as peak_deposits_usd,
        first_value(total_deposits_usd) over (
            partition by cert order by report_date
        ) as first_deposits_usd
    from {{ ref('stg_financials') }}
)

select
    bank_quarter_id,
    cert,
    report_date,
    total_assets_usd,
    total_deposits_usd,
    peak_deposits_usd,
    round(peak_deposits_usd / nullif(first_deposits_usd, 0), 2)           as growth_x,
    round((total_deposits_usd / nullif(peak_deposits_usd, 0) - 1) * 100, 1) as below_peak_pct,
    (
        peak_deposits_usd / nullif(first_deposits_usd, 0) > 2
        and total_deposits_usd / nullif(peak_deposits_usd, 0) - 1 < -0.10
        and total_assets_usd >= 10e9
    ) as warning_flag
from base