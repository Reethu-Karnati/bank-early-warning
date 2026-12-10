# Bank Early-Warning System

**Could public data have warned us before Silicon Valley Bank failed?**

A data pipeline that pulls quarterly reports for every FDIC-insured US bank and flags banks showing early warning signs. It uses two signals for two kinds of crisis, is tested on both the 2023 bank collapses and the 2008 financial crisis, and runs on a quarterly schedule with Airflow.

## Pipeline

Airflow DAG `bank_early_warning_pipeline` (runs quarterly, full run about 1 minute):

```
ingest_financials ─┐
                   ├─> load_raw ──> dbt_build
ingest_mergers ────┘
```

FDIC API → Python (`ingest_fdic.py`, `step16_all_mergers.py`) → CSV → `load_raw.py` → DuckDB → dbt staging models (cleaned and tested) → `bank_risk_score` (warning signals)

![dbt lineage graph](docs/lineage.png)

## Releases

| Version | What it added |
| --- | --- |
| v0.1 | Explored SVB and other failed banks; first deposit-based warning rules |
| v1.0 | All US banks; combined deposit rule; DuckDB SQL; dbt pipeline with tests |
| v2.0 | 2008 backtest; merger-adjusted growth; Texas ratio credit signal; two-signal risk score in dbt |
| v2.1 | Texas ratio adjusted for government-guaranteed bad loans (removed the last 2022 false alarm) |
| v3.0 | Orchestrated with Apache Airflow 3: one DAG, parallel downloads, retries, quarterly schedule |

## The two signals

| Signal | Catches | Rule |
| --- | --- | --- |
| **Deposit signal** | Deposit runs (like 2023) | Deposits grew more than 2x from the start (adjusted for mergers) **and** are now more than 10% below their peak; bank had at least $1B deposits at the start |
| **Capital signal** | Bad-loan crises (like 2008) | Adjusted Texas ratio above 50%: (bad loans − government-guaranteed bad loans + repossessed property) ÷ (core capital + loan-loss reserves) |

A bank over $10B in assets is flagged if **either** signal fires.

## Results

**2023 collapses (data as of Dec 31, 2022, 162 banks over $10B): 3 flagged, all 3 collapsed**

| Flagged bank | Signal | What happened |
| --- | --- | --- |
| Silicon Valley Bank | Deposit | Failed March 10, 2023 |
| Signature Bank | Deposit | Failed March 12, 2023 |
| Silvergate Bank | Deposit | Announced voluntary liquidation March 8, 2023 |

How false alarms were removed, each for a reason found in the data:

| Fix | Removed |
| --- | --- |
| Growth adjusted for mergers and absorptions (FDIC structure-change codes 221, 223) | First Horizon, First Interstate |
| Texas ratio instead of the plain bad-loan ratio (accounts for capital) | Beal Bank USA |
| Government-guaranteed bad loans removed from the Texas ratio (99.3% of MidFirst's bad loans were guaranteed) | MidFirst Bank |

First Republic was **not** caught: its deposits kept growing until the run in early 2023.

**2008 crisis (data as of June 30, 2008; outcomes Aug 2008 – Dec 2011)**

| Rule | Group | Flagged | Failed or rescued | Failures caught | Lift |
| --- | --- | --- | --- | --- | --- |
| Bad loans > 5% | All 8,541 banks (base 4.9%) | 534 | 28.1% | 35.7% | 5.7x |
| Texas ratio > 50% | All banks | 344 | 41.9% | 34.3% | 8.5x |
| Adjusted Texas ratio > 50% | All banks | 330 | 43.6% | 34.3% | 8.9x |
| Adjusted Texas ratio > 50% | 118 large banks (base 16.1%) | 4 | 100.0% | 21.1% | 6.2x |

- Each change was re-tested on the earlier period to make sure it removed false alarms without losing real catches.
- The deposit signal alone missed the big 2008 failures: they came from bad loans, not deposit runs. That is why the capital signal was added.

## Known limitations

- **Tuned after the fact:** the deposit rule was improved after seeing 2023 outcomes. On 2008, a period it was not tuned on, about half of its flags were real distress.
- **Small samples:** only a handful of large banks are flagged in each period.
- **Partially guaranteed loans:** the FDIC field (`NCGTYPAR`) includes loans that are only partly guaranteed, so subtracting it fully slightly understates risk.
- **Internal restructurings** inside large banking groups can still look like growth.
- **Reporting delay:** banks file quarterly reports weeks after quarter-end; backtests count only failures after a report would have been available.

## Data sources

- [FDIC BankFind Suite API](https://api.fdic.gov/banks/docs/): `financials`, `failures`, `institutions` and `history` endpoints. Free and public.
- Field definitions: the FDIC financials dictionary, `https://api.fdic.gov/banks/docs/risview_properties.yaml`.
- Dollar amounts from the FDIC are in **thousands**; dbt staging models convert them to dollars.

## Project structure

| Path | What it does |
| --- | --- |
| `dags/bank_pipeline_dag.py` | Airflow DAG: the 4 pipeline tasks, their order, schedule and retries |
| `ingest_fdic.py` | Downloads all banks' quarterly data for a range of years: `python ingest_fdic.py 2020 2023` |
| `step16_all_mergers.py` | Downloads mergers and absorptions for a date range |
| `load_raw.py` | Loads the CSVs into DuckDB (`raw_financials`, `raw_mergers`) |
| `bank_dbt/models/staging/` | `stg_financials`, `stg_mergers` with data tests |
| `bank_dbt/models/marts/bank_risk_score.sql` | Deposit signal, capital signal, final risk flag |
| `step1_...` to `step30_...` | The exploration and backtests, in the order they were built |

## How to run

**Pipeline only:**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install requests pandas duckdb dbt-duckdb
python ingest_fdic.py 2020 2023
python step16_all_mergers.py 2020-01-01 2022-12-31
python load_raw.py
cd bank_dbt
dbt build
```

**With Airflow (separate environment, so Airflow's pinned packages don't affect the pipeline):**

```bash
python3.12 -m venv ~/airflow_venv
source ~/airflow_venv/bin/activate
pip install "apache-airflow==3.3.2" --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-3.3.2/constraints-3.12.txt"
ln -s "$(pwd)/dags" ~/airflow/dags     # run once, from the project folder
airflow standalone                     # then open http://localhost:8080
```

Update the `PROJECT` path at the top of `dags/bank_pipeline_dag.py` to your own folder.

## Tools

Python, pandas, requests, REST APIs, DuckDB, SQL (CTEs, window functions, joins), dbt (models, sources, data tests, docs), Apache Airflow 3 (DAGs, BashOperator, scheduling, retries), Git/GitHub.

## Roadmap

- Dashboard of the current watchlist
- Customer complaint data (CFPB) as a third signal, classified with an LLM
- Migrate the dbt project to dbt v2
- Handle internal restructurings inside banking groups
