# Bank Early-Warning System

**Could we have spotted Silicon Valley Bank before it failed?**

A data pipeline that pulls quarterly financial data for every FDIC-insured US bank and flags the ones showing early warning signs. It is tested against the real 2023 bank collapses.

## Headline result

Using only public data available at the end of December 2022:

> **Of 162 US banks with more than $10B in assets, the rule flagged 5. Three of them collapsed within ten weeks.**

| Flagged bank | Assets | Deposit growth to peak | Below peak (Dec 2022) | What happened |
| --- | --- | --- | --- | --- |
| Silicon Valley Bank | $209.0B | 3.2x | −12.5% | Failed March 10, 2023 |
| Signature Bank | $110.4B | 2.6x | −18.8% | Failed March 12, 2023 |
| First Horizon Bank | $78.7B | 2.2x | −14.3% | Still operating (growth came from a 2020 merger) |
| First Interstate Bank | $32.2B | 2.4x | −10.7% | Still operating |
| Silvergate Bank | $11.4B | 7.1x | −55.9% | Announced voluntary liquidation March 8, 2023 |

| Measure | Value |
| --- | --- |
| Large banks that collapsed in early 2023 (base rate) | 4 of 162 (2.5%) |
| Flagged banks that collapsed (precision) | 3 of 5 (60%) |
| Collapses caught (recall) | 3 of 4 (75%) |
| Lift over a random pick | about 24x |

**The rule:** deposits grew more than **2x** from Q1 2020 to their peak **and** then fell more than **10%** below that peak.

## Pipeline

Raw FDIC data (Python) → `stg_financials` (cleaned and tested in dbt) → `bank_warning_flags` (warning rule)

![dbt lineage graph](docs/lineage.png)

## How the rule was built

1. Pulled **64,445 rows** (4,700–5,200 banks × 13 quarters, Q1 2020 to Q1 2023) from the FDIC API, with a completeness check on every load.
2. A single signal (deposits more than 10% below peak) flagged **583 banks** across all sizes: too many false alarms.
3. Comparing each bank with the industry's own drop (−3.5% in Dec 2022) did not reduce false alarms at a single date.
4. Combining **boom growth + deep fall** cut alarms to **45 banks**. Limiting to banks over $10B cut it to **5**.
5. Rewrote the logic from pandas into SQL (DuckDB window functions) and checked that both gave identical results.

## Known limitations

- **One period, small sample:** 5 flags in one quarter. The rule needs testing on other years before it can be called reliable.
- **First Republic Bank** was missed: its deposits kept growing until the run in Q1 2023.
- **Mergers look like boom growth** (First Horizon roughly doubled through its 2020 merger). Merger history still needs to be handled.
- **Outcome labels:** voluntary liquidations (like Silvergate) are not on the FDIC failures list, so outcomes need more than one source.

## Data sources

- [FDIC BankFind Suite API](https://api.fdic.gov/banks/docs/): `financials`, `failures` and `institutions` endpoints. Free and public.
- Dollar amounts from the FDIC are in **thousands**.

## Scripts

| Script | What it does |
| --- | --- |
| `step1_pull_svb.py` | Pulls 10 quarters of SVB financials |
| `step2_pull_failed_banks.py` | Pulls SVB, Signature, First Republic and JPMorgan for the same quarters |
| `step3_deposit_change.py` | Quarter-over-quarter deposit change and distance below peak (pandas) |
| `step4_all_banks_one_quarter.py` | All US banks for one quarter, with a completeness check |
| `step5_all_banks_all_quarters.py` | All US banks for 13 quarters |
| `step6_rank_all_banks.py` | Ranks every bank's deposit drop |
| `step7_combined_rule.py` | Combined warning rule and named watchlist |
| `step8_duckdb_first_query.py` | Loads raw data into DuckDB; industry deposit totals |
| `step9_sql_below_peak.py` | Below-peak rule in SQL (window function), validated against pandas |
| `step10_relative_to_industry.py` | Each bank's drop compared with the industry's |
| `step11_combined_by_size.py` | Combined rule for banks over $10B (headline result) |

## How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install requests pandas duckdb
python step5_all_banks_all_quarters.py
python step8_duckdb_first_query.py
python step11_combined_by_size.py
```

## Tools

Python, pandas, requests, REST APIs, DuckDB (SQL, window functions), Git/GitHub.

Planned: dbt models and tests, Airflow or Dagster scheduling, a dashboard, merger handling, backtests on other years, and LLM classification of CFPB complaint data.
