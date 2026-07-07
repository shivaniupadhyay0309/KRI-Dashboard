# 🎀 Business KRI Dashboard

An interactive executive Key Risk Indicator dashboard (Streamlit + Plotly) with a pink & white theme.

## Run it
```bash
pip install -r requirements.txt
streamlit run app.py
```
Opens at http://localhost:8501

## What's inside
- **7 KPI cards**: Total Risks, Critical Risks, High Risk %, Compliance Score, Avg Risk Score, Risk Mitigation, Risk Resolution
- **8 Plotly charts**: Monthly Trends, Severity Distribution, Risk Heatmap (Impact × Likelihood), Department-wise Risks, Category Analysis, Compliance Trend, Ownership Analysis, Resolution Timeline
- **8 sidebar filters**: Business Unit, Department, Region, Risk Level, Month, Quarter, Risk Owner, Status
- **Interactive risk register** with search, sort, colour gradients + **CSV download**
- **650-row realistic sample dataset** generated on load (seeded, so it's stable)

All KPIs and charts recalculate live as you change filters. Swap `generate_data()` with your own DataFrame to plug in real data.
