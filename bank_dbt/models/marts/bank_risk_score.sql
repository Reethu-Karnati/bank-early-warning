with bank as (
    select
        *,
        max(total_deposits_usd) over (
            partition by cert order by report_date
            rows between unbounded preceding and current row
        ) as peak_deposits_usd,
        first_value(total_deposits_usd) over (
            partition by cert order by report_date
        ) as first_deposits_usd,
        row_number() over (partition by cert order by report_date) as quarter_number
    from {{ ref('stg_financials') }}
),

start_deposits as (
    select cert, total_deposits_usd as start_deposits_usd
    from bank
    where quarter_number = 1
),

absorbed as (
    select
        m.acquirer_cert                as cert,
        count(*)                       as mergers,
        sum(s.start_deposits_usd)      as absorbed_start_deposits_usd
    from {{ ref('stg_mergers') }} m
    join start_deposits s on s.cert = m.absorbed_cert
    group by m.acquirer_cert
),

scored as (
    select
        b.bank_quarter_id,
        b.cert,
        b.report_date,
        b.total_assets_usd,
        b.total_deposits_usd,
        b.first_deposits_usd,
        coalesce(a.mergers, 0) as mergers,
        round(b.peak_deposits_usd
              / nullif(b.first_deposits_usd + coalesce(a.absorbed_start_deposits_usd, 0), 0), 2)
            as growth_adjusted_x,
        round((b.total_deposits_usd / nullif(b.peak_deposits_usd, 0) - 1) * 100, 1)
            as below_peak_pct,
        round((b.noncurrent_loans_usd - coalesce(b.guaranteed_noncurrent_loans_usd, 0) + b.repossessed_property_usd)
              / nullif(b.tier1_capital_usd + b.loan_loss_reserves_usd, 0) * 100, 1)
            as texas_ratio_pct
    from bank b
    left join absorbed a on a.cert = b.cert
)

select
    s.*,
    i.bank_name,
    i.city,
    i.state,
    coalesce(first_deposits_usd >= 1e9
             and growth_adjusted_x > 2
             and below_peak_pct < -10, false)       as deposit_signal,
    coalesce(texas_ratio_pct > 50, false)           as capital_signal,
    total_assets_usd >= 10e9                        as is_large_bank,
    total_assets_usd >= 10e9
      and (coalesce(first_deposits_usd >= 1e9 and growth_adjusted_x > 2 and below_peak_pct < -10, false)
           or coalesce(texas_ratio_pct > 50, false)) as risk_flag
from scored s
left join {{ ref('stg_institutions') }} i on i.cert = s.cert