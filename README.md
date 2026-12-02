# Bank Early-Warning System

**Could we have spotted Silicon Valley Bank before it failed?**

A data pipeline that pulls quarterly financial data for every FDIC-insured US bank and flags the ones showing early warning signs. It is tested against the real 2023 bank failures.

## Key results so far

Using only public data available at the end of December 2022:

- Pulled **64,445 rows** (4,700–5,200 banks × 13 quarters, Q1 2020 to Q1 2023) from the FDIC API.
- A simple rule (deposits more than 10% below peak) flagged **583 banks**, which is too many false alarms.
- A **combined rule** (deposits grew more than 2x **and** then fell more than 10% from peak) cut that to **45 banks**.
- Of those 45, the two largest were **Silicon Valley Bank** and **Signature Bank**, both of which failed in March 2023. **Silvergate Bank** (also flagged) announced a voluntary liquidation in the same week.

## Known limitations

- **First Republic Bank** is not caught: its deposits kept growing until the run in Q1 2023.
- **Mergers** look like "boom growth" (for example, First Horizon after its 2020 merger). Merger history still needs to be handled.
- Voluntary liquidations (like Silvergate) are not on the FDIC failures list, so outcome labels need more than one source.

## Data sources

- [FDIC BankFind Suite API](https://api.fdic.gov/banks/docs/): `financials`, `failures` and `institutions` endpoints. Free and public.
- Dollar amounts from the FDIC are in **thousands**.

## Scripts

| Script | What it does |
| --- | --- |
| `step1_pull_svb.py` | Pulls 10 quarters of SVB financials |
| `step2_pull_failed_banks.py` | Pulls SVB, Signature, First Republic and JPMorgan for the same quarters |
| `step3_deposit_change.py` | Quarter-over-quarter deposit change and distance below peak |
| `step4_all_banks_one_quarter.py` | All US banks for one quarter, with a completeness check |
| `step5_all_banks_all_quarters.py` | All US banks for 13 quarters |
| `step6_rank_all_banks.py` | Ranks every bank's deposit drop |
| `step7_combined_rule.py` | Combined warning rule and named watchlist |

## How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install requests pandas
python step5_all_banks_all_quarters.py
python step7_combined_rule.py
```

## Tools

Python, pandas, requests, REST APIs, Git/GitHub. Planned: DuckDB, dbt, Airflow or Dagster, data quality tests, a dashboard, and LLM classification of CFPB complaint data.
