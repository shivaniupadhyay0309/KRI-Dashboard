"""
Business KRI (Key Risk Indicator) Dashboard
--------------------------------------------
A modern, interactive executive risk dashboard built with Streamlit + Plotly.
Pink & white theme, gradient header, rounded cards, responsive layout.

Run:
    pip install -r requirements.txt
    streamlit run app.py
"""

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

# ----------------------------------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Business KRI Dashboard",
    page_icon="🎀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# THEME  (Pink & White)
# ----------------------------------------------------------------------------
PINK        = "#E91E63"
PINK_LIGHT  = "#FF6F91"
PINK_SOFT   = "#F8BBD0"
BLUSH       = "#FCE4EC"
MAROON      = "#AD1457"
WHITE       = "#FFFFFF"
TEXT_DARK   = "#4A1C33"

# Ordered severity palette (used consistently across charts)
SEVERITY_ORDER  = ["Critical", "High", "Medium", "Low"]
SEVERITY_COLORS = {
    "Critical": "#AD1457",
    "High":     "#E91E63",
    "Medium":   "#F06292",
    "Low":      "#F8BBD0",
}
STATUS_COLORS = {
    "Open":        "#AD1457",
    "In Progress": "#E91E63",
    "Mitigated":   "#F06292",
    "Resolved":    "#F48FB1",
    "Closed":      "#F8BBD0",
}
PINK_SEQ = ["#FCE4EC", "#F8BBD0", "#F48FB1", "#F06292", "#E91E63", "#C2185B", "#AD1457"]

st.markdown(f"""
<style>
    /* ---- app background ---- */
    .stApp {{
        background: linear-gradient(180deg, #FFF5F8 0%, #FFFFFF 60%);
    }}
    /* ---- gradient header ---- */
    .kri-header {{
        background: linear-gradient(120deg, {MAROON} 0%, {PINK} 45%, {PINK_LIGHT} 100%);
        padding: 32px 40px;
        border-radius: 24px;
        margin-bottom: 26px;
        box-shadow: 0 10px 30px rgba(233,30,99,0.28);
    }}
    .kri-header h1 {{
        color: #FFFFFF; font-size: 34px; font-weight: 800;
        margin: 0; letter-spacing: 0.3px;
    }}
    .kri-header p {{
        color: #FFE3EE; font-size: 15px; margin: 6px 0 0 0; font-weight: 400;
    }}
    /* ---- KPI cards ---- */
    .kpi-card {{
        background: #FFFFFF;
        border: 1px solid {PINK_SOFT};
        border-radius: 20px;
        padding: 20px 22px;
        box-shadow: 0 6px 18px rgba(233,30,99,0.10);
        transition: transform .18s ease, box-shadow .18s ease;
        height: 100%;
    }}
    .kpi-card:hover {{
        transform: translateY(-4px);
        box-shadow: 0 12px 26px rgba(233,30,99,0.22);
    }}
    .kpi-label {{
        color: {MAROON}; font-size: 13px; font-weight: 600;
        text-transform: uppercase; letter-spacing: .6px; margin: 0;
    }}
    .kpi-value {{
        color: {TEXT_DARK}; font-size: 32px; font-weight: 800; margin: 6px 0 2px 0;
    }}
    .kpi-sub {{ font-size: 12.5px; font-weight: 600; margin: 0; }}
    .kpi-icon {{ font-size: 22px; float: right; opacity: .85; }}
    /* ---- section titles ---- */
    .section-title {{
        color: {MAROON}; font-size: 20px; font-weight: 700;
        margin: 26px 0 6px 0; padding-left: 10px;
        border-left: 5px solid {PINK};
    }}
    /* ---- chart container card ---- */
    .block-container {{ padding-top: 1.5rem; }}
    /* sidebar */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {BLUSH} 0%, #FFFFFF 100%);
    }}
    section[data-testid="stSidebar"] h2 {{ color: {MAROON}; }}
    /* buttons */
    .stDownloadButton button {{
        background: linear-gradient(120deg, {PINK} 0%, {PINK_LIGHT} 100%);
        color: white; border: none; border-radius: 12px;
        font-weight: 600; padding: 10px 18px;
    }}
    .stDownloadButton button:hover {{ opacity: .92; color: white; }}
    #MainMenu, footer {{ visibility: hidden; }}
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# SAMPLE DATA GENERATION
# ----------------------------------------------------------------------------
@st.cache_data
def generate_data(n=650, seed=42):
    rng = np.random.default_rng(seed)

    business_units = ["Retail Banking", "Corporate Banking", "Wealth Management",
                      "Insurance", "Digital & Technology", "Operations"]
    departments = {
        "Retail Banking":       ["Lending", "Branch Ops", "Customer Service"],
        "Corporate Banking":    ["Trade Finance", "Credit", "Treasury"],
        "Wealth Management":    ["Advisory", "Portfolio", "Onboarding"],
        "Insurance":            ["Claims", "Underwriting", "Actuarial"],
        "Digital & Technology": ["Cybersecurity", "Infrastructure", "Product"],
        "Operations":           ["Compliance", "Procurement", "HR"],
    }
    regions   = ["North", "South", "East", "West", "Central"]
    categories = ["Operational", "Financial", "Cyber & IT", "Compliance",
                  "Strategic", "Reputational", "Credit", "Market"]
    owners = ["A. Sharma", "R. Mehta", "P. Nair", "S. Kapoor", "V. Reddy",
              "N. Iyer", "K. Bose", "D. Gupta", "M. Fernandes", "T. Khanna"]
    levels = SEVERITY_ORDER

    # date span: last 12 months
    today = datetime(2026, 6, 30)
    start = today - timedelta(days=365)

    rows = []
    for i in range(n):
        bu = rng.choice(business_units)
        dept = rng.choice(departments[bu])
        cat = rng.choice(categories)
        region = rng.choice(regions)
        owner = rng.choice(owners)

        # likelihood & impact 1-5 -> risk score 1-25
        likelihood = int(rng.integers(1, 6))
        impact = int(rng.integers(1, 6))
        score = likelihood * impact

        if score >= 16:   level = "Critical"
        elif score >= 10: level = "High"
        elif score >= 5:  level = "Medium"
        else:             level = "Low"

        identified = start + timedelta(days=int(rng.integers(0, 365)))

        # status depends loosely on severity
        status = rng.choice(
            ["Open", "In Progress", "Mitigated", "Resolved", "Closed"],
            p=[0.18, 0.24, 0.22, 0.20, 0.16]
        )

        resolved_date = pd.NaT
        resolution_days = np.nan
        if status in ("Resolved", "Closed"):
            base_days = {"Critical": 12, "High": 22, "Medium": 38, "Low": 55}[level]
            resolution_days = max(1, int(rng.normal(base_days, base_days * 0.35)))
            resolved_date = identified + timedelta(days=resolution_days)
            if resolved_date > today:
                resolved_date = today

        # compliance score per risk (higher = better controlled)
        comp = np.clip(rng.normal(
            {"Critical": 68, "High": 76, "Medium": 84, "Low": 91}[level], 6), 40, 100)

        mitigation_pct = np.clip(rng.normal(
            {"Open": 15, "In Progress": 50, "Mitigated": 82,
             "Resolved": 95, "Closed": 100}[status], 8), 0, 100)

        rows.append({
            "Risk ID": f"RSK-{1000 + i}",
            "Risk Title": f"{cat} risk in {dept}",
            "Business Unit": bu,
            "Department": dept,
            "Region": region,
            "Risk Category": cat,
            "Risk Level": level,
            "Likelihood": likelihood,
            "Impact": impact,
            "Risk Score": score,
            "Status": status,
            "Risk Owner": owner,
            "Date Identified": identified,
            "Date Resolved": resolved_date,
            "Resolution Days": resolution_days,
            "Compliance Score": round(comp, 1),
            "Mitigation %": round(mitigation_pct, 1),
        })

    df = pd.DataFrame(rows)
    df["Month"] = df["Date Identified"].dt.strftime("%b %Y")
    df["Month Sort"] = df["Date Identified"].dt.to_period("M").dt.to_timestamp()
    df["Quarter"] = "Q" + df["Date Identified"].dt.quarter.astype(str) + " " + \
                    df["Date Identified"].dt.year.astype(str)
    return df.sort_values("Date Identified").reset_index(drop=True)


df_all = generate_data()

# ----------------------------------------------------------------------------
# HEADER
# ----------------------------------------------------------------------------
st.markdown(f"""
<div class="kri-header">
    <span style="float:right;font-size:40px;opacity:.9;">🎀</span>
    <h1>Business KRI Dashboard</h1>
    <p>Executive Key Risk Indicator monitoring &nbsp;•&nbsp; enterprise-wide risk posture, compliance & mitigation</p>
</div>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# SIDEBAR FILTERS
# ----------------------------------------------------------------------------
st.sidebar.markdown("## 🔍 Filters")

def multi(label, col):
    opts = sorted(df_all[col].dropna().unique().tolist())
    return st.sidebar.multiselect(label, opts, default=opts)

bu_f     = multi("Business Unit", "Business Unit")
dept_f   = multi("Department", "Department")
region_f = multi("Region", "Region")
level_f  = st.sidebar.multiselect("Risk Level", SEVERITY_ORDER, default=SEVERITY_ORDER)

months_sorted = df_all.sort_values("Month Sort")["Month"].unique().tolist()
month_f   = st.sidebar.multiselect("Month", months_sorted, default=months_sorted)
quarter_f = multi("Quarter", "Quarter")
owner_f   = multi("Risk Owner", "Risk Owner")
status_f  = multi("Status", "Status")

st.sidebar.markdown("---")
st.sidebar.caption("Adjust filters to update every KPI and chart in real time.")

# apply filters
df = df_all[
    df_all["Business Unit"].isin(bu_f) &
    df_all["Department"].isin(dept_f) &
    df_all["Region"].isin(region_f) &
    df_all["Risk Level"].isin(level_f) &
    df_all["Month"].isin(month_f) &
    df_all["Quarter"].isin(quarter_f) &
    df_all["Risk Owner"].isin(owner_f) &
    df_all["Status"].isin(status_f)
].copy()

if df.empty:
    st.warning("No records match the current filters. Try widening your selection.")
    st.stop()

# ----------------------------------------------------------------------------
# KPI CALCULATIONS
# ----------------------------------------------------------------------------
total_risks     = len(df)
critical_risks  = int((df["Risk Level"] == "Critical").sum())
high_risk_pct   = (df["Risk Level"].isin(["Critical", "High"]).sum() / total_risks) * 100
compliance      = df["Compliance Score"].mean()
avg_score       = df["Risk Score"].mean()
mitigation_rate = df["Mitigation %"].mean()
resolved_rate   = (df["Status"].isin(["Resolved", "Closed"]).sum() / total_risks) * 100

def kpi_card(label, value, sub, sub_color, icon):
    return f"""
    <div class="kpi-card">
        <span class="kpi-icon">{icon}</span>
        <p class="kpi-label">{label}</p>
        <p class="kpi-value">{value}</p>
        <p class="kpi-sub" style="color:{sub_color};">{sub}</p>
    </div>
    """

st.markdown('<div class="section-title">Executive KPIs</div>', unsafe_allow_html=True)

r1 = st.columns(4)
r2 = st.columns(3)

with r1[0]:
    st.markdown(kpi_card("Total Risks", f"{total_risks:,}",
                         "Active risk register", MAROON, "📋"), unsafe_allow_html=True)
with r1[1]:
    st.markdown(kpi_card("Critical Risks", f"{critical_risks:,}",
                         f"{critical_risks/total_risks*100:.1f}% of total",
                         "#AD1457", "🚨"), unsafe_allow_html=True)
with r1[2]:
    st.markdown(kpi_card("High Risk %", f"{high_risk_pct:.1f}%",
                         "Critical + High share",
                         "#E91E63", "⚠️"), unsafe_allow_html=True)
with r1[3]:
    comp_col = "#2E7D32" if compliance >= 80 else "#E91E63"
    st.markdown(kpi_card("Compliance Score", f"{compliance:.1f}",
                         "Avg control strength", comp_col, "✅"), unsafe_allow_html=True)
with r2[0]:
    st.markdown(kpi_card("Avg Risk Score", f"{avg_score:.1f}",
                         "Scale 1–25", "#C2185B", "📊"), unsafe_allow_html=True)
with r2[1]:
    st.markdown(kpi_card("Risk Mitigation", f"{mitigation_rate:.1f}%",
                         "Avg mitigation progress", "#F06292", "🛡️"), unsafe_allow_html=True)
with r2[2]:
    st.markdown(kpi_card("Risk Resolution", f"{resolved_rate:.1f}%",
                         "Resolved or closed", "#2E7D32", "🎯"), unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# CHART HELPERS
# ----------------------------------------------------------------------------
def style_fig(fig, height=360):
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=48, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT_DARK, family="Segoe UI, sans-serif"),
        title=dict(font=dict(size=16, color=MAROON)),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        xaxis=dict(gridcolor="#F3D9E4"),
        yaxis=dict(gridcolor="#F3D9E4"),
    )
    return fig

# ----------------------------------------------------------------------------
# ROW A: Monthly Trends  |  Severity Distribution
# ----------------------------------------------------------------------------
st.markdown('<div class="section-title">Risk Trends & Distribution</div>', unsafe_allow_html=True)
cA1, cA2 = st.columns([1.4, 1])

with cA1:
    trend = (df.groupby(["Month Sort", "Month", "Risk Level"])
               .size().reset_index(name="Count"))
    fig = px.line(trend.sort_values("Month Sort"), x="Month", y="Count",
                  color="Risk Level", markers=True,
                  color_discrete_map=SEVERITY_COLORS,
                  category_orders={"Risk Level": SEVERITY_ORDER},
                  title="Monthly Risk Trends")
    fig.update_traces(line=dict(width=3))
    st.plotly_chart(style_fig(fig), use_container_width=True)

with cA2:
    sev = df["Risk Level"].value_counts().reindex(SEVERITY_ORDER).fillna(0).reset_index()
    sev.columns = ["Risk Level", "Count"]
    fig = px.pie(sev, names="Risk Level", values="Count", hole=0.55,
                 color="Risk Level", color_discrete_map=SEVERITY_COLORS,
                 category_orders={"Risk Level": SEVERITY_ORDER},
                 title="Risk Severity Distribution")
    fig.update_traces(textinfo="percent+label", textposition="inside")
    st.plotly_chart(style_fig(fig), use_container_width=True)

# ----------------------------------------------------------------------------
# ROW B: Heatmap  |  Department-wise
# ----------------------------------------------------------------------------
st.markdown('<div class="section-title">Risk Exposure</div>', unsafe_allow_html=True)
cB1, cB2 = st.columns(2)

with cB1:
    heat = df.pivot_table(index="Impact", columns="Likelihood",
                          values="Risk ID", aggfunc="count").fillna(0)
    heat = heat.reindex(index=[5, 4, 3, 2, 1], columns=[1, 2, 3, 4, 5], fill_value=0)
    fig = go.Figure(go.Heatmap(
        z=heat.values, x=[f"L{c}" for c in heat.columns],
        y=[f"I{r}" for r in heat.index],
        colorscale=[[0, BLUSH], [0.5, PINK_LIGHT], [1, MAROON]],
        text=heat.values.astype(int), texttemplate="%{text}",
        colorbar=dict(title="Risks")))
    fig.update_layout(title="Risk Heatmap (Impact × Likelihood)")
    st.plotly_chart(style_fig(fig), use_container_width=True)

with cB2:
    dept = (df.groupby(["Department", "Risk Level"]).size()
              .reset_index(name="Count"))
    fig = px.bar(dept, x="Count", y="Department", color="Risk Level",
                 orientation="h", color_discrete_map=SEVERITY_COLORS,
                 category_orders={"Risk Level": SEVERITY_ORDER},
                 title="Department-wise Risks")
    fig.update_layout(barmode="stack", yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(style_fig(fig), use_container_width=True)

# ----------------------------------------------------------------------------
# ROW C: Category Analysis  |  Compliance Trend
# ----------------------------------------------------------------------------
cC1, cC2 = st.columns(2)

with cC1:
    cat = (df.groupby("Risk Category")
             .agg(Count=("Risk ID", "count"),
                  AvgScore=("Risk Score", "mean")).reset_index())
    fig = px.bar(cat.sort_values("Count"), x="Count", y="Risk Category",
                 orientation="h", color="AvgScore",
                 color_continuous_scale=PINK_SEQ,
                 title="Risk Category Analysis")
    fig.update_coloraxes(colorbar_title="Avg<br>Score")
    st.plotly_chart(style_fig(fig), use_container_width=True)

with cC2:
    comp_trend = (df.groupby(["Month Sort", "Month"])
                    .agg(Compliance=("Compliance Score", "mean")).reset_index()
                    .sort_values("Month Sort"))
    fig = px.area(comp_trend, x="Month", y="Compliance",
                  title="Compliance Trend", markers=True)
    fig.update_traces(line=dict(color=PINK, width=3),
                      fillcolor="rgba(233,30,99,0.15)")
    fig.add_hline(y=80, line_dash="dash", line_color=MAROON,
                  annotation_text="Target 80", annotation_position="top left")
    fig.update_yaxes(range=[40, 100])
    st.plotly_chart(style_fig(fig), use_container_width=True)

# ----------------------------------------------------------------------------
# ROW D: Ownership  |  Resolution Timeline
# ----------------------------------------------------------------------------
st.markdown('<div class="section-title">Ownership & Resolution</div>', unsafe_allow_html=True)
cD1, cD2 = st.columns(2)

with cD1:
    own = (df.groupby("Risk Owner")
             .agg(Total=("Risk ID", "count"),
                  Critical=("Risk Level", lambda s: (s == "Critical").sum()))
             .reset_index().sort_values("Total", ascending=True))
    fig = go.Figure()
    fig.add_bar(y=own["Risk Owner"], x=own["Total"], orientation="h",
                name="Total Risks", marker_color=PINK_SOFT)
    fig.add_bar(y=own["Risk Owner"], x=own["Critical"], orientation="h",
                name="Critical", marker_color=MAROON)
    fig.update_layout(barmode="overlay", title="Risk Ownership Analysis")
    st.plotly_chart(style_fig(fig), use_container_width=True)

with cD2:
    res = df.dropna(subset=["Resolution Days"])
    if not res.empty:
        timeline = (res.groupby(["Month Sort", "Month"])
                       .agg(AvgDays=("Resolution Days", "mean"),
                            Count=("Risk ID", "count")).reset_index()
                       .sort_values("Month Sort"))
        fig = px.scatter(timeline, x="Month", y="AvgDays", size="Count",
                         color="AvgDays", color_continuous_scale=PINK_SEQ,
                         title="Risk Resolution Timeline (avg days)")
        fig.add_trace(go.Scatter(x=timeline["Month"], y=timeline["AvgDays"],
                                 mode="lines", line=dict(color=PINK, width=2),
                                 showlegend=False))
        fig.update_coloraxes(showscale=False)
        st.plotly_chart(style_fig(fig), use_container_width=True)
    else:
        st.info("No resolved risks in the current selection.")

# ----------------------------------------------------------------------------
# INTERACTIVE RISK TABLE + CSV DOWNLOAD
# ----------------------------------------------------------------------------
st.markdown('<div class="section-title">Interactive Risk Register</div>', unsafe_allow_html=True)

tcol1, tcol2 = st.columns([3, 1])
with tcol1:
    search = st.text_input("Search risks (ID, title, owner, department...)", "")
with tcol2:
    sort_by = st.selectbox("Sort by", ["Risk Score", "Date Identified",
                                       "Compliance Score", "Mitigation %"])

table = df.copy()
if search:
    mask = table.apply(lambda r: search.lower() in
                       " ".join(map(str, r.values)).lower(), axis=1)
    table = table[mask]

table = table.sort_values(sort_by, ascending=False)

show_cols = ["Risk ID", "Risk Title", "Business Unit", "Department", "Region",
             "Risk Category", "Risk Level", "Risk Score", "Status", "Risk Owner",
             "Compliance Score", "Mitigation %", "Date Identified"]

styled = (table[show_cols].style
          .background_gradient(subset=["Risk Score"], cmap="RdPu")
          .background_gradient(subset=["Compliance Score"], cmap="PuRd_r")
          .format({"Date Identified": lambda d: d.strftime("%d %b %Y"),
                   "Compliance Score": "{:.1f}", "Mitigation %": "{:.1f}"}))

st.dataframe(styled, use_container_width=True, height=420)
st.caption(f"Showing {len(table):,} of {total_risks:,} filtered risks.")

csv = table[show_cols].to_csv(index=False).encode("utf-8")
st.download_button("⬇️  Download filtered risks (CSV)", data=csv,
                   file_name="kri_risk_register.csv", mime="text/csv")

st.markdown(f"""
<div style="text-align:center;color:{PINK};font-size:12.5px;margin-top:28px;">
    🎀 Business KRI Dashboard &nbsp;•&nbsp; built with Streamlit &amp; Plotly &nbsp;•&nbsp;
    sample data for demonstration
</div>
""", unsafe_allow_html=True)
