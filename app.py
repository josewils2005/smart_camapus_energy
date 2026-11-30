import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =========================================================
# SMART CAMPUS ENERGY MONITORING SYSTEM
# Run: streamlit run app.py
# Keep the monthly CSV in the same folder as this file.
# =========================================================

st.set_page_config(
    page_title="Smart Campus | Energy Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------- THEME ---------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background: #f3f6fb;
    color: #182338;
}
.block-container {
    max-width: 1500px;
    padding-top: 1.5rem;
    padding-bottom: 2.5rem;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101d35 0%, #172b4d 100%);
}
[data-testid="stSidebar"] * {
    color: #eef4ff !important;
}
[data-testid="stSidebar"] .stCaption {
    color: #aebed7 !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-baseweb="input"] > div {
    background: #233958;
    border-color: #405778;
}
h1, h2, h3 {
    font-family: 'Manrope', sans-serif;
    color: #172b4d;
    letter-spacing: -0.5px;
}
.hero {
    background: linear-gradient(115deg, #10213d 0%, #1b4265 60%, #167d78 100%);
    padding: 28px 32px;
    border-radius: 20px;
    color: white;
    margin-bottom: 22px;
    box-shadow: 0 12px 28px rgba(20, 48, 82, .14);
}
.hero h1 {
    color: white !important;
    font-size: 30px;
    margin: 0 0 8px 0;
}
.hero p {
    color: #d6e5f5;
    margin: 0;
    font-size: 14px;
}
.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,.13);
    color: #e8f6ff;
    border: 1px solid rgba(255,255,255,.2);
    padding: 6px 11px;
    border-radius: 30px;
    font-size: 11px;
    margin-bottom: 12px;
    letter-spacing: .5px;
}
.metric-card {
    background: #ffffff;
    border: 1px solid #e5ebf3;
    border-radius: 16px;
    padding: 17px 19px;
    box-shadow: 0 5px 18px rgba(30, 55, 90, .045);
    min-height: 122px;
}
.metric-label {
    color: #738198;
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .7px;
}
.metric-value {
    color: #172b4d;
    font-family: 'Manrope', sans-serif;
    font-size: 25px;
    font-weight: 800;
    margin-top: 8px;
}
.metric-note {
    color: #7c8aa0;
    font-size: 11px;
    margin-top: 3px;
}
.section-head {
    font-family: 'Manrope', sans-serif;
    color: #172b4d;
    font-size: 18px;
    font-weight: 800;
    margin: 12px 0 12px 0;
}
.panel {
    background: white;
    border: 1px solid #e6ecf4;
    border-radius: 16px;
    padding: 16px 18px 8px 18px;
    box-shadow: 0 5px 18px rgba(30, 55, 90, .035);
}
div[data-testid="stTabs"] button {
    border-radius: 10px;
    font-weight: 700;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
    background: #e4f3f1;
    color: #087c72;
}
.stAlert {
    border-radius: 12px;
}
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e6ecf4;
    padding: 15px 17px;
    border-radius: 15px;
    box-shadow: 0 5px 18px rgba(30, 55, 90, .04);
}
[data-testid="stDataFrame"] {
    border: 1px solid #e6ecf4;
    border-radius: 12px;
}
footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ----------------------- DATA ----------------------------

DATA_FILE = Path(__file__).parent / "smart_campus_energy_dataset_monthly.csv"


@st.cache_data
def load_data(path):
    data = pd.read_csv(path)
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")

    numeric_cols = [
        "Consumption_kWh", "Estimated_Cost_INR",
        "CO2_Emissions_tCO2", "Occupancy_Count",
        "Energy_Intensity_kWh_per_person", "Peak_Load_kW",
        "Solar_Generation_kWh", "Temperature_C"
    ]

    for col in numeric_cols:
        data[col] = pd.to_numeric(
            data[col], errors="coerce"
        ).fillna(0)

    text_cols = [
        "Building", "Zone", "Time_Period", "Data_Type",
        "Alert_Flag", "Alert_Severity", "Alert_Detail"
    ]

    for col in text_cols:
        data[col] = data[col].fillna("").astype(str)

    data["Grid_Consumption_kWh"] = (
        data["Consumption_kWh"] - data["Solar_Generation_kWh"]
    ).clip(lower=0)

    data["Day"] = data["Date"].dt.day_name()
    data["Month"] = data["Date"].dt.strftime("%b")

    return data.dropna(subset=["Date"])


if not DATA_FILE.exists():
    st.error(
        "Dataset not found. Place "
        "smart_campus_energy_dataset_monthly.csv "
        "in the same folder as app.py."
    )
    st.stop()

df = load_data(DATA_FILE)

# ----------------------- SIDEBAR -------------------------

with st.sidebar:
    st.markdown("## ⚡ CAMPUS ENERGY")
    st.caption("INTELLIGENCE & SUSTAINABILITY")
    st.markdown("---")
    st.markdown("### Dashboard filters")

    min_date = df["Date"].min().date()
    max_date = df["Date"].max().date()

    date_range = st.date_input(
        "Date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date, end_date = min_date, max_date

    all_buildings = sorted(df["Building"].unique())

    selected_buildings = st.multiselect(
        "Select buildings",
        all_buildings,
        default=all_buildings
    )

    selected_periods = st.multiselect(
        "Time period",
        sorted(df["Time_Period"].unique()),
        default=sorted(df["Time_Period"].unique())
    )

    selected_types = st.multiselect(
        "Data category",
        ["Actual", "Forecast"],
        default=["Actual", "Forecast"]
    )

    st.markdown("---")
    st.caption("CAMPUS ENERGY MONITORING")
    st.caption("Academic demonstration • Synthetic dataset")

# ----------------------- FILTER DATA ---------------------

filtered = df[
    df["Date"].dt.date.between(start_date, end_date)
    & df["Building"].isin(selected_buildings)
    & df["Time_Period"].isin(selected_periods)
    & df["Data_Type"].isin(selected_types)
].copy()

actual = filtered[filtered["Data_Type"] == "Actual"].copy()
forecast = filtered[filtered["Data_Type"] == "Forecast"].copy()

if filtered.empty:
    st.warning(
        "No data matches the selected filters. "
        "Please adjust the filters."
    )
    st.stop()

# ----------------------- HEADER --------------------------

st.markdown("""
<div class="hero">
    <div class="hero-tag">
        CHRIST UNIVERSITY • SMART CAMPUS INITIATIVE
    </div>
    <h1>Energy Monitoring Dashboard</h1>
    <p>
        Monitor consumption, understand energy patterns and track
        the campus transition towards cleaner and more efficient energy.
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown(
    f"<div style='color:#718096;font-size:12px;margin:-8px 0 16px 2px;'>"
    f"REPORTING PERIOD: <b>{start_date:%d %b %Y}</b> — "
    f"<b>{end_date:%d %b %Y}</b> &nbsp; • &nbsp; "
    f"{len(selected_buildings)} BUILDINGS SELECTED</div>",
    unsafe_allow_html=True
)

# ----------------------- KPI VALUES ----------------------

consumption = actual["Consumption_kWh"].sum()
cost = actual["Estimated_Cost_INR"].sum()
co2 = actual["CO2_Emissions_tCO2"].sum()
solar = actual["Solar_Generation_kWh"].sum()
grid = actual["Grid_Consumption_kWh"].sum()

solar_share = solar / consumption * 100 if consumption else 0
forecast_total = forecast["Consumption_kWh"].sum()


def metric_card(label, value, note, icon):
    st.markdown(
        f"""
        <div class="metric-card">
            <div style="display:flex;justify-content:space-between;align-items:center;">
                <div class="metric-label">{label}</div>
                <div style="font-size:20px;">{icon}</div>
            </div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


st.markdown(
    "<div class='section-head'>Campus performance at a glance</div>",
    unsafe_allow_html=True
)

k1, k2, k3, k4, k5 = st.columns(5)

with k1:
    metric_card(
        "Energy consumed", f"{consumption:,.0f} kWh",
        "Actual records in selected period", "⚡"
    )

with k2:
    metric_card(
        "Energy cost", f"₹{cost:,.0f}",
        "Estimated electricity expense", "₹"
    )

with k3:
    metric_card(
        "Carbon emissions", f"{co2:,.2f} t",
        "Estimated CO₂ from grid electricity", "🌿"
    )

with k4:
    metric_card(
        "Solar generated", f"{solar:,.0f} kWh",
        f"{solar_share:.1f}% of actual consumption", "☀️"
    )

with k5:
    metric_card(
        "Grid electricity", f"{grid:,.0f} kWh",
        "Calculated consumption minus solar", "🔌"
    )

st.caption(
    "KPI cards use actual records only. "
    "Forecast values are displayed separately."
)

# ----------------------- NAVIGATION ---------------------

overview, buildings, trends, prediction, alerts, sustainability = st.tabs([
    "  Overview  ",
    "  Buildings  ",
    "  Trends  ",
    "  Prediction  ",
    "  Alerts  ",
    "  Sustainability  "
])

chart_template = "plotly_white"

# ----------------------- OVERVIEW ------------------------

with overview:
    st.markdown(
        "<div class='section-head'>Energy overview</div>",
        unsafe_allow_html=True
    )

    col1, col2 = st.columns([1.25, 1])

    with col1:
        daily = actual.groupby(
            "Date", as_index=False
        )["Consumption_kWh"].sum()

        fig = px.area(
            daily,
            x="Date",
            y="Consumption_kWh",
            title="Daily electricity consumption",
            markers=True,
            color_discrete_sequence=["#16877d"]
        )

        fig.update_traces(
            line=dict(width=3),
            fillcolor="rgba(22,135,125,0.12)"
        )

        fig.update_layout(
            template=chart_template,
            height=350,
            margin=dict(l=10, r=10, t=55, b=10),
            xaxis_title="",
            yaxis_title="Energy (kWh)"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        mix = pd.DataFrame({
            "Source": ["Solar", "Grid"],
            "Energy": [solar, grid]
        })

        fig = px.pie(
            mix,
            names="Source",
            values="Energy",
            hole=.68,
            title="Campus energy mix",
            color="Source",
            color_discrete_map={
                "Solar": "#18a58e",
                "Grid": "#496987"
            }
        )

        fig.update_layout(
            template=chart_template,
            height=350,
            margin=dict(l=10, r=10, t=55, b=10),
            legend=dict(orientation="h", y=-.08)
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent+label"
        )

        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)

    with col3:
        by_building = actual.groupby(
            "Building", as_index=False
        )["Consumption_kWh"].sum()

        by_building = by_building.sort_values(
            "Consumption_kWh", ascending=True
        )

        fig = px.bar(
            by_building,
            x="Consumption_kWh",
            y="Building",
            orientation="h",
            text_auto=".0f",
            title="Consumption by building",
            color="Consumption_kWh",
            color_continuous_scale=[
                "#b9dcd8", "#087e76"
            ]
        )

        fig.update_layout(
            template=chart_template,
            height=330,
            margin=dict(l=10, r=10, t=55, b=10),
            xaxis_title="Energy (kWh)",
            yaxis_title="",
            coloraxis_showscale=False
        )

        st.plotly_chart(fig, use_container_width=True)

    with col4:
        period = actual.groupby(
            "Time_Period", as_index=False
        )["Consumption_kWh"].sum()

        fig = px.bar(
            period,
            x="Time_Period",
            y="Consumption_kWh",
            text_auto=".0f",
            title="Morning vs evening usage",
            color="Time_Period",
            color_discrete_map={
                "Morning": "#2a9d8f",
                "Evening": "#54769a"
            }
        )

        fig.update_layout(
            template=chart_template,
            height=330,
            margin=dict(l=10, r=10, t=55, b=10),
            xaxis_title="",
            yaxis_title="Energy (kWh)",
            showlegend=False
        )

        st.plotly_chart(fig, use_container_width=True)

    st.markdown(
        "<div class='section-head'>Latest energy records</div>",
        unsafe_allow_html=True
    )

    st.dataframe(
        actual[[
            "Date", "Building", "Zone", "Time_Period",
            "Consumption_kWh", "Solar_Generation_kWh",
            "Grid_Consumption_kWh", "Estimated_Cost_INR"
        ]].sort_values(
            "Date", ascending=False
        ).head(12),
        use_container_width=True,
        hide_index=True
    )

# ----------------------- BUILDINGS -----------------------

with buildings:
    st.markdown(
        "<div class='section-head'>Building performance analysis</div>",
        unsafe_allow_html=True
    )

    building_summary = actual.groupby(
        "Building", as_index=False
    ).agg(
        Consumption=("Consumption_kWh", "sum"),
        Solar=("Solar_Generation_kWh", "sum"),
        Grid=("Grid_Consumption_kWh", "sum"),
        Average_Intensity=(
            "Energy_Intensity_kWh_per_person", "mean"
        ),
        Peak_Load=("Peak_Load_kW", "max")
    )

    c1, c2 = st.columns(2)

    with c1:
        fig = px.bar(
            building_summary,
            x="Building",
            y=["Solar", "Grid"],
            barmode="stack",
            title="Solar and grid electricity by building",
            color_discrete_map={
                "Solar": "#18a58e",
                "Grid": "#496987"
            }
        )

        fig.update_layout(
            template=chart_template,
            height=360,
            margin=dict(l=10, r=10, t=55, b=10),
            yaxis_title="Energy (kWh)",
            xaxis_title=""
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:
        zone = actual.groupby(
            "Zone", as_index=False
        )["Consumption_kWh"].sum()

        fig = px.bar(
            zone.sort_values("Consumption_kWh"),
            x="Consumption_kWh",
            y="Zone",
            orientation="h",
            title="Zone-wise electricity consumption",
            color_discrete_sequence=["#347f9c"]
        )

        fig.update_layout(
            template=chart_template,
            height=360,
            margin=dict(l=10, r=10, t=55, b=10),
            xaxis_title="Energy (kWh)",
            yaxis_title=""
        )

        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)

    with c3:
        fig = px.bar(
            building_summary,
            x="Building",
            y="Average_Intensity",
            title="Average energy intensity",
            color_discrete_sequence=["#e3a64b"]
        )

        fig.update_layout(
            template=chart_template,
            height=330,
            margin=dict(l=10, r=10, t=55, b=10),
            xaxis_title="",
            yaxis_title="kWh per person"
        )

        st.plotly_chart(fig, use_container_width=True)

    with c4:
        fig = px.bar(
            building_summary,
            x="Building",
            y="Peak_Load",
            title="Maximum peak load by building",
            color_discrete_sequence=["#6676b8"]
        )

        fig.update_layout(
            template=chart_template,
            height=330,
            margin=dict(l=10, r=10, t=55, b=10),
            xaxis_title="",
            yaxis_title="Peak load (kW)"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        building_summary,
        use_container_width=True,
        hide_index=True
    )

# ----------------------- TRENDS --------------------------

with trends:
    st.markdown(
        "<div class='section-head'>Consumption patterns and drivers</div>",
        unsafe_allow_html=True
    )

    daily_building = actual.groupby(
        ["Date", "Building"], as_index=False
    )["Consumption_kWh"].sum()

    fig = px.line(
        daily_building,
        x="Date",
        y="Consumption_kWh",
        color="Building",
        markers=True,
        title="Daily consumption trend by building"
    )

    fig.update_layout(
        template=chart_template,
        height=390,
        margin=dict(l=10, r=10, t=55, b=10),
        xaxis_title="",
        yaxis_title="Energy (kWh)"
    )

    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)

    with c1:
        fig = px.scatter(
            actual,
            x="Occupancy_Count",
            y="Consumption_kWh",
            color="Building",
            size="Peak_Load_kW",
            hover_data=["Date", "Zone", "Time_Period"],
            title="Occupancy vs electricity consumption"
        )

        fig.update_layout(
            template=chart_template,
            height=350,
            margin=dict(l=10, r=10, t=55, b=10)
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.scatter(
            actual,
            x="Temperature_C",
            y="Consumption_kWh",
            color="Building",
            hover_data=["Date", "Zone"],
            title="Temperature vs electricity consumption"
        )

        fig.update_layout(
            template=chart_template,
            height=350,
            margin=dict(l=10, r=10, t=55, b=10),
            xaxis_title="Temperature (°C)",
            yaxis_title="Energy (kWh)"
        )

        st.plotly_chart(fig, use_container_width=True)

# ----------------------- PREDICTION ----------------------

with prediction:
    st.markdown(
        "<div class='section-head'>Energy demand forecast</div>",
        unsafe_allow_html=True
    )

    if forecast.empty:
        st.info(
            "Select a date range that includes the forecast dates "
            "(18–24 November 2026)."
        )

    else:
        actual_daily = actual.groupby(
            "Date", as_index=False
        )["Consumption_kWh"].sum()

        actual_daily["Category"] = "Actual"

        forecast_daily = forecast.groupby(
            "Date", as_index=False
        )["Consumption_kWh"].sum()

        forecast_daily["Category"] = "Forecast"

        combined = pd.concat(
            [actual_daily, forecast_daily],
            ignore_index=True
        )

        fig = px.line(
            combined,
            x="Date",
            y="Consumption_kWh",
            color="Category",
            markers=True,
            title="Historical and forecast electricity consumption",
            color_discrete_map={
                "Actual": "#16877d",
                "Forecast": "#e5a23b"
            }
        )

        fig.update_layout(
            template=chart_template,
            height=400,
            margin=dict(l=10, r=10, t=55, b=10),
            xaxis_title="",
            yaxis_title="Energy (kWh)"
        )

        st.plotly_chart(fig, use_container_width=True)

        f1, f2, f3 = st.columns(3)

        f1.metric(
            "Forecast consumption",
            f"{forecast['Consumption_kWh'].sum():,.0f} kWh"
        )

        f2.metric(
            "Forecast solar generation",
            f"{forecast['Solar_Generation_kWh'].sum():,.0f} kWh"
        )

        f3.metric(
            "Forecast period",
            f"{forecast['Date'].nunique()} days"
        )

        forecast_building = forecast.groupby(
            "Building", as_index=False
        )["Consumption_kWh"].sum()

        fig = px.bar(
            forecast_building,
            x="Building",
            y="Consumption_kWh",
            color_discrete_sequence=["#d69b43"],
            title="Forecast demand by building"
        )

        fig.update_layout(
            template=chart_template,
            height=330,
            margin=dict(l=10, r=10, t=55, b=10),
            xaxis_title="",
            yaxis_title="Energy (kWh)"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.info(
        "Forecast values are pre-generated synthetic estimates from the CSV. "
        "They are not produced by a trained machine-learning model."
    )

# ----------------------- ALERTS --------------------------

with alerts:
    st.markdown(
        "<div class='section-head'>Energy alerts and exceptions</div>",
        unsafe_allow_html=True
    )

    alert_data = actual[
        actual["Alert_Flag"].str.lower() == "yes"
    ].copy()

    if alert_data.empty:
        st.success(
            "No alerts are recorded for the selected filters."
        )

        st.caption(
            "Alerts will appear here when Alert_Flag is set to Yes "
            "in the dataset."
        )

    else:
        st.metric("Active alert records", len(alert_data))

        for _, row in alert_data.sort_values(
            "Date", ascending=False
        ).iterrows():

            st.warning(
                f"**{row['Alert_Severity']} — "
                f"{row['Building']} / {row['Zone']}**  \n"
                f"{row['Date'].date()} • {row['Time_Period']} • "
                f"{row['Consumption_kWh']:.0f} kWh  \n"
                f"{row['Alert_Detail']}"
            )

        st.dataframe(
            alert_data[[
                "Date", "Building", "Zone", "Consumption_kWh",
                "Alert_Severity", "Alert_Detail"
            ]],
            use_container_width=True,
            hide_index=True
        )

# ----------------------- SUSTAINABILITY ------------------

with sustainability:
    st.markdown(
        "<div class='section-head'>Renewable energy and campus sustainability</div>",
        unsafe_allow_html=True
    )

    s1, s2, s3 = st.columns(3)

    s1.metric("Solar generation", f"{solar:,.0f} kWh")
    s2.metric("Grid electricity", f"{grid:,.0f} kWh")
    s3.metric("Solar contribution", f"{solar_share:.1f}%")

    c1, c2 = st.columns(2)

    with c1:
        mix = pd.DataFrame({
            "Energy source": ["Solar", "Grid"],
            "Energy (kWh)": [solar, grid]
        })

        fig = px.pie(
            mix,
            names="Energy source",
            values="Energy (kWh)",
            hole=.62,
            title="Renewable and grid energy share",
            color="Energy source",
            color_discrete_map={
                "Solar": "#18a58e",
                "Grid": "#496987"
            }
        )

        fig.update_layout(
            template=chart_template,
            height=360,
            margin=dict(l=10, r=10, t=55, b=10)
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:
        env = actual.groupby(
            "Building", as_index=False
        ).agg(
            CO2=("CO2_Emissions_tCO2", "sum"),
            Solar=("Solar_Generation_kWh", "sum")
        )

        fig = px.bar(
            env,
            x="Building",
            y="CO2",
            title="Estimated CO₂ emissions by building",
            color_discrete_sequence=["#6d9b83"]
        )

        fig.update_layout(
            template=chart_template,
            height=360,
            margin=dict(l=10, r=10, t=55, b=10),
            xaxis_title="",
            yaxis_title="CO₂ emissions (tons)"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.markdown(
        "<div class='section-head'>Suggested energy-saving actions</div>",
        unsafe_allow_html=True
    )

    a1, a2, a3 = st.columns(3)

    with a1:
        st.markdown("**☀️ Improve solar utilization**")
        st.caption(
            "Align high-energy daytime activities with periods "
            "of strong solar generation."
        )

    with a2:
        st.markdown("**⚡ Manage peak demand**")
        st.caption(
            "Avoid operating multiple high-load devices "
            "simultaneously where possible."
        )

    with a3:
        st.markdown("**🌱 Track building efficiency**")
        st.caption(
            "Review energy intensity and investigate buildings "
            "with higher usage per person."
        )

# ----------------------- FOOTER --------------------------

st.markdown("---")

st.markdown(
    "<div style='text-align:center;color:#8794a8;font-size:11px;'>"
    "SMART CAMPUS ENERGY MONITORING SYSTEM &nbsp; • &nbsp; "
    "ACADEMIC DEMONSTRATION DASHBOARD &nbsp; • &nbsp; SYNTHETIC DATASET"
    "</div>",
    unsafe_allow_html=True
)