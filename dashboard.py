import duckdb
import streamlit as st

st.set_page_config(page_title="Bank Early-Warning System", layout="wide")
st.title("Bank Early-Warning System")
st.caption("FDIC data → DuckDB → dbt risk score. Banks over $10B in assets.")

# read_only so the dashboard never blocks the pipeline from writing
con = duckdb.connect("banks.duckdb", read_only=True)

dates = con.execute(
    "select distinct report_date from bank_risk_score order by report_date desc"
).fetchdf()["report_date"]
chosen = st.selectbox("Quarter", dates)

df = con.execute("""
        select bank_name,
           city || ', ' || state as location,
           cert,
           round(total_assets_usd / 1e9, 1) as assets_billions,
           growth_adjusted_x,
           below_peak_pct,
           texas_ratio_pct,
           deposit_signal,
           capital_signal,
           risk_flag
    from bank_risk_score
    where is_large_bank and report_date = ?
    order by risk_flag desc, total_assets_usd desc
""", [chosen]).fetchdf()

flagged = df[df["risk_flag"]]
st.metric("Large banks flagged", f"{len(flagged)} of {len(df)}")
st.subheader("Flagged banks")
st.dataframe(flagged, use_container_width=True, hide_index=True)