# India TaxFlow Analytics

## Problem Statement
India collects over ₹33 lakh crore in taxes annually, but citizens have no accessible way to understand how that money flows — from collection to state transfers to ministry spending to actual development outcomes.

This project turns raw government budget data into actionable insights for policymakers, journalists, and informed citizens.

## What I Found (Key Insights)

1. **Only ~2% of Indians pay income tax** — the burden is concentrated. GST now carries the revenue load.
2. **Revenue grew 8x in 18 years** but fiscal deficit persists — spending scales with collection.
3. **6 states contribute ~60% of GST** — geographic revenue concentration creates vulnerability.
4. **Several ministries consistently under-spend** their allocations — unspent = opportunity lost.
5. **Literacy strongly correlates with tax capacity** — education investment has measurable fiscal ROI.
6. **Parliament costs ₹4,500+ Crore/year** — session productivity metrics are absent from public discourse.

## Business Value
- Finance ministry can use cluster analysis to prioritize under-funded states
- Budget committees can track utilization rates as KPIs
- Policy teams can model impact of improved tax compliance on development outcomes

## Project Structure
```
india_taxflow/
├── raw_tax_revenue.csv          ← Raw data (intentionally messy)
├── raw_taxpayers.csv
├── raw_expenditure.csv
├── raw_state_data.csv
├── raw_parliament.csv
├── india_taxflow_analysis.ipynb ← All cleaning, EDA, ML, forecasting
├── app.py                       ← Streamlit dashboard
└── requirements.txt
```

## How to Run

```bash
# Install dependencies
pip install -r requirements.txt

# Step 1: Run notebook (generates cleaned CSVs)
jupyter notebook india_taxflow_analysis.ipynb

# Step 2: Launch dashboard
streamlit run app.py
```

## Data Sources
- Union Budget documents (2005–2024)
- Income Tax Department Annual Reports
- GST Network (GSTN) state-wise data
- RBI Handbook of Statistics
- Lok Sabha records
- CAG audit reports

## Tech Stack
Python · Pandas · Scikit-learn · Statsmodels · Plotly · Streamlit
