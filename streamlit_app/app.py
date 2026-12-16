import os

import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

TABLE_NAMES = [
    "gold.daily_rides",
    "gold.hourly_profile",
    "gold.station_day",
    "gold.weather_daily",
    "ops.dq_results",
    "ops.schema_registry",
]

st.set_page_config(
    page_title="Data Engineering | Mobilité Montréal",
    page_icon="🚲",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- DESIGN ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background:
      radial-gradient(ellipse at 10% 0%, #173d58 0%, transparent 38%),
      radial-gradient(ellipse at 90% 10%, #26305a 0%, transparent 35%),
      #0a1220;
    color: #edf5ff;
}
.block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#101e32,#111827);
    border-right: 1px solid #243a54;
}
[data-testid="stSidebar"] * { color: #dceaff; }
.hero {
    background: linear-gradient(115deg,#123a52 0%,#174b63 48%,#26366a 100%);
    border: 1px solid #36718c;
    border-radius: 24px;
    padding: 34px 38px;
    margin-bottom: 25px;
    box-shadow: 0 15px 45px #02081770;
}
.eyebrow {
    color:#68e2d1;
    font-size: .78rem;
    font-weight:800;
    letter-spacing:2.5px;
}
.hero h1 {
    color:white;
    font-size:2.65rem;
    font-weight:800;
    margin:12px 0 5px;
}
.hero p { color:#d2e6f5; font-size:1rem; margin:5px 0; }
.hero .author { margin-top:22px; color:#bcece8; }
.section-title {
    font-size:1.35rem;
    font-weight:800;
    color:#e9f4ff;
    margin:22px 0 12px;
}
.kpi {
    background:linear-gradient(145deg,#172b43,#142238);
    border:1px solid #2b4662;
    border-radius:17px;
    padding:19px 20px;
    min-height:118px;
    box-shadow:0 8px 24px #02081735;
}
.kpi-label { color:#9db6d0; font-size:.82rem; font-weight:600; }
.kpi-value { color:#ffffff; font-size:1.85rem; font-weight:800; margin-top:7px; }
.kpi-note { color:#64d9cb; font-size:.76rem; margin-top:2px; }
.panel {
    background:#111f32;
    border:1px solid #293f59;
    border-radius:18px;
    padding:16px;
}
div[data-testid="stMetric"] {
    background:#172b43;
    border:1px solid #2b4662;
    padding:15px;
    border-radius:15px;
}
div[data-testid="stMetricLabel"] { color:#a9c0d8; }
div[data-testid="stMetricValue"] { color:white; }
.stTabs [data-baseweb="tab"] { color:#b9d0e8; }
.stTabs [aria-selected="true"] { color:#65e2d3 !important; }
hr { border-color:#2a4059; }
footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

# ---------- DATA ----------
@st.cache_resource
def get_engine():
    if not DATABASE_URL:
        return None
    return create_engine(DATABASE_URL, pool_pre_ping=True)

@st.cache_data(ttl=300)
def load_tables():
    engine = get_engine()
    if engine is None:
        return {}
    with engine.connect() as con:
        tables = {}
        for name in TABLE_NAMES:
            if name == "gold.station_day":
                tables[name] = pd.read_sql_query(
                    """SELECT station_key,
                              SUM(departures + arrivals) AS ride_count
                       FROM gold.station_day
                       GROUP BY station_key
                       ORDER BY ride_count DESC
                       LIMIT 20""", con)
                tables["station_count"] = pd.read_sql_query(
                    "SELECT COUNT(*) AS n FROM gold.station_day", con
                ).iloc[0, 0]
                tables["station_column_count"] = len(
                    pd.read_sql_query("SELECT * FROM gold.station_day LIMIT 0", con).columns
                )
            else:
                tables[name] = pd.read_sql_query(f"SELECT * FROM {name}", con)
        return tables

tables = load_tables()

def get_table(name):
    return tables.get(name, pd.DataFrame()).copy()

def find_col(df, options):
    if df.empty:
        return None
    cols = {str(c).lower(): c for c in df.columns}
    for option in options:
        if option.lower() in cols:
            return cols[option.lower()]
    for c in df.columns:
        cl = str(c).lower()
        if any(option.lower() in cl for option in options):
            return c
    return None

def num(s):
    return pd.to_numeric(s, errors="coerce")

def fmt(value):
    try:
        return f"{float(value):,.0f}"
    except (ValueError, TypeError):
        return "—"

def make_chart(fig, height=390):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color="#dceaff"),
        title=dict(font=dict(size=17, color="#f0f6ff")),
        margin=dict(l=15,r=15,t=55,b=15),
        legend=dict(orientation="h", y=-0.22),
        hoverlabel=dict(bgcolor="#172b43", font_color="white"),
        xaxis=dict(showgrid=False, zeroline=False),
        yaxis=dict(gridcolor="#263a52", zeroline=False),
    )
    st.plotly_chart(fig, use_container_width=True)

def kpi(label, value, note):
    st.markdown(
        f'<div class="kpi"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-note">{note}</div></div>',
        unsafe_allow_html=True
    )

def heading(title, subtitle=None):
    st.markdown(f'<div class="section-title">{title}</div>',
                unsafe_allow_html=True)
    if subtitle:
        st.caption(subtitle)

if not DATABASE_URL:
    st.error("DATABASE_URL is not configured.")
    st.stop()

if not tables:
    st.error("Could not load Gold tables from Neon PostgreSQL.")
    st.stop()

daily = get_table("gold.daily_rides")
hourly = get_table("gold.hourly_profile")
stations = get_table("gold.station_day")
station_count = tables.get("station_count", 0)

def inventory_row_count(name, frame):
    return int(station_count) if name == "gold.station_day" else len(frame)

def inventory_column_count(name, frame):
    if name == "gold.station_day":
        return int(tables.get("station_column_count", len(frame.columns)))
    return len(frame.columns)

weather = get_table("gold.weather_daily")
dq = get_table("ops.dq_results")
registry = get_table("ops.schema_registry")

daily_date = find_col(daily, ["date", "ride_date", "day", "started_at"])
daily_rides = find_col(daily, ["ride_count", "total_rides", "rides_count", "rides"])
daily_season = find_col(daily, ["season", "year"])

# ---------- NAVIGATION ----------
st.sidebar.markdown("## ⚙️ DATA ENGINEERING")
st.sidebar.caption("BIXI & WEATHER DATA PLATFORM")
page = st.sidebar.radio(
    "PLATFORM",
    ["Executive Overview", "Data Engineering",
     "Ride Trends", "Hourly Mobility",
     "Station Intelligence", "Weather Insights", "Data Quality"]
)
st.sidebar.divider()
st.sidebar.markdown("### PROJECT")
st.sidebar.markdown("**Abdelhafid Masmi**")
st.sidebar.caption("Data Engineering")
st.sidebar.markdown("**Instructor**")
st.sidebar.caption("Steve Ataky, Ph.D.")
st.sidebar.divider()
st.sidebar.caption("BIXI DATA · 2021 / 2023 / 2024")
st.sidebar.caption("Neon PostgreSQL · Cloud database")

# ---------- HEADER ----------
st.markdown("""
<div class="hero" style="
 background:linear-gradient(115deg,#101b32 0%,#173c58 55%,#252d5e 100%);
 border:1px solid #3d6687;
 border-radius:26px;
 padding:34px;
 box-shadow:0 20px 55px #02081780;
">
 <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px">
  <span style="color:#65e2d0;font-weight:800;letter-spacing:2px">
   VANIER COLLEGE
  </span>
  <span style="color:#b7c9df;font-size:13px">
   DATA SCIENCE & AI · SPRINT 2
  </span>
  <span style="
   background:linear-gradient(90deg,#174e62,#293d70);
   border:1px solid #4c849a;
   color:#85eadc;
   padding:8px 13px;
   border-radius:20px;
   font-size:12px;
   font-weight:800;
   letter-spacing:.5px">
   SPRINT 2 · 2026
  </span>
 </div>
 <div style="margin-top:32px">
  <div style="font-size:clamp(2.4rem,6vw,4.4rem);
   font-weight:900;line-height:1.03;letter-spacing:-2px;color:#ffffff">
   DATA<br>ENGINEERING
  </div>
  <div style="font-size:clamp(1.5rem,3vw,2.2rem);
   color:#65e2d0;font-weight:750;margin-top:15px">
   Mobilité Montréal
  </div>
  <div style="color:#c4d7ed;font-size:1.05rem;margin-top:8px">
   End-to-End BIXI & Weather Data Platform
  </div>
 </div>
 <div style="display:flex;align-items:center;justify-content:center;
  background:linear-gradient(135deg,#163a53,#243b68);
  border-radius:19px;margin:26px 0 22px;padding:12px">
  <svg viewBox="0 0 900 250" width="100%" role="img"
   aria-label="Illustration of a modern city bicycle">
   <defs>
    <linearGradient id="bikeFrame" x1="0" y1="0" x2="1" y2="1">
     <stop offset="0%" stop-color="#78f0d7"/>
     <stop offset="100%" stop-color="#42a9ff"/>
    </linearGradient>
   </defs>
   <g fill="none" stroke="#a7c9df" stroke-width="7" opacity=".9">
    <circle cx="220" cy="164" r="70"/>
    <circle cx="680" cy="164" r="70"/>
   </g>
   <g fill="none" stroke="url(#bikeFrame)" stroke-width="11"
    stroke-linecap="round" stroke-linejoin="round">
    <path d="M220 164 L350 164 L430 55 L520 164 L220 164"/>
    <path d="M350 164 L520 164 L680 164"/>
    <path d="M430 55 L520 164"/>
    <path d="M410 55 L458 55"/>
    <path d="M520 164 L560 55"/>
    <path d="M535 55 L590 55"/>
    <path d="M350 164 L315 80"/>
   </g>
   <g fill="none" stroke="#d6e8f5" stroke-width="7" stroke-linecap="round">
    <path d="M290 72 L340 72"/>
    <path d="M315 72 L315 91"/>
    <path d="M535 55 L570 30"/>
   </g>
   <circle cx="520" cy="164" r="12" fill="#65e2d0"/>
   <circle cx="350" cy="164" r="12" fill="#65e2d0"/>
   <g fill="#65e2d0" opacity=".7">
    <circle cx="100" cy="55" r="4"/>
    <circle cx="790" cy="65" r="5"/>
    <circle cx="750" cy="205" r="3"/>
    <circle cx="145" cy="215" r="4"/>
   </g>
  </svg>
 </div>
 <div style="display:flex;flex-wrap:wrap;gap:9px;margin-bottom:25px">
  <span style="background:#174e50;color:#8af0d9;padding:8px 12px;
   border-radius:8px;font-size:11px;font-weight:800">01 · INGESTION</span>
  <span style="background:#1d3e65;color:#a8d2ff;padding:8px 12px;
   border-radius:8px;font-size:11px;font-weight:800">02 · SCHEMA</span>
  <span style="background:#3b315e;color:#d5baff;padding:8px 12px;
   border-radius:8px;font-size:11px;font-weight:800">03 · QUALITY</span>
  <span style="background:#55402c;color:#ffd69a;padding:8px 12px;
   border-radius:8px;font-size:11px;font-weight:800">04 · ANALYTICS</span>
 </div>
 <div style="border-top:1px solid #48617e;padding-top:19px">
  <div style="color:#ffffff;font-weight:750;font-size:16px">
   Prepared by Abdelhafid Masmi
  </div>
  <div style="color:#ffffff;font-weight:750;font-size:16px;margin-top:10px">
   Instructor: Steve Ataky, Ph.D.
  </div>
  <div style="color:#b6cbe2;font-size:14px;margin-top:8px">
   Date: December 14, 2026
  </div>
  <div style="color:#65e2d0;font-size:11px;letter-spacing:1.2px;
   margin-top:17px;font-weight:800">
   BRONZE → SILVER → GOLD · DOCKER DEPLOYMENT
  </div>
 </div>
</div>
""", unsafe_allow_html=True)

# ---------- OVERVIEW ----------
if page == "Executive Overview":
    heading("Executive Overview", "A consolidated view of the BIXI data platform.")

    total_rides = 0
    if daily_rides:
        total_rides = num(daily[daily_rides]).sum()

    c = st.columns(4)
    with c[0]: kpi("TOTAL DAILY RIDES", fmt(total_rides), "Sum of daily Gold records")
    with c[1]: kpi("DAILY RECORDS", fmt(len(daily)), "Gold daily mart")
    with c[2]: kpi("STATION-DAY RECORDS", fmt(station_count), "Station-level mart")
    with c[3]: kpi("WEATHER RECORDS", fmt(len(weather)), "Daily weather mart")

    heading("Daily mobility activity", "Ride volume over the available reporting period.")
    if daily_date and daily_rides:
        d = daily.copy()
        d[daily_date] = pd.to_datetime(d[daily_date], errors="coerce")
        d[daily_rides] = num(d[daily_rides])
        d = d.dropna(subset=[daily_date, daily_rides]).sort_values(daily_date)
        fig = px.area(
            d, x=daily_date, y=daily_rides,
            color=daily_season if daily_season else None,
            color_discrete_sequence=["#55dbc9","#65a8ff","#b28cff"],
            labels={daily_date:"Date", daily_rides:"Rides"},
            title="BIXI daily ride volume",
        )
        fig.update_traces(line_width=2)
        make_chart(fig, 420)
    else:
        st.info("Daily ride chart requires a recognizable date and ride-count column.")

    a,b = st.columns(2)
    with a:
        heading("Hourly profile")
        if not hourly.empty:
            hc = find_col(hourly, ["hour", "hour_of_day"])
            hv = find_col(hourly, ["ride_count", "total_rides", "rides_count", "rides"])
            hs = find_col(hourly, ["season", "year"])
            if hc and hv:
                h = hourly.copy()
                h[hv] = num(h[hv])
                fig = px.bar(h, x=hc, y=hv, color=hs if hs else None,
                             barmode="group",
                             color_discrete_sequence=["#55dbc9","#65a8ff","#b28cff"],
                             title="Rides by hour")
                make_chart(fig, 340)
            else:
                st.info("Hourly columns not recognized.")
        else:
            st.info("Hourly mart unavailable.")

    with b:
        heading("Weather coverage")
        if not weather.empty:
            wc = find_col(weather, ["temp_mean_c", "mean_temp", "temperature"])
            if wc:
                w = weather.copy()
                w[wc] = num(w[wc])
                fig = px.histogram(
                    w.dropna(subset=[wc]), x=wc, nbins=24,
                    color_discrete_sequence=["#65a8ff"],
                    title="Distribution of daily mean temperature"
                )
                make_chart(fig, 340)
            else:
                st.dataframe(weather.head(10), use_container_width=True)
        else:
            st.info("Weather mart unavailable.")

    heading("Platform inventory")
    inventory = pd.DataFrame({
        "Data mart": [name for name, df in tables.items()
                      if isinstance(df, pd.DataFrame)],
        "Rows": [inventory_row_count(name, df) for name, df in tables.items()
                 if isinstance(df, pd.DataFrame)]
    })
    st.dataframe(inventory, use_container_width=True, hide_index=True)


# ---------- DATA ENGINEERING ----------
elif page == "Data Engineering":
    heading("⚙️ Data Engineering Command Center",
            "Pipeline architecture, data lineage, storage and operational observability.")

    st.markdown("""
    <div class="hero">
      <div class="eyebrow">END-TO-END DATA PLATFORM</div>
      <h1>From Raw Data to Intelligence</h1>
      <p>BIXI ingestion · Schema adaptation · Quality-controlled transformations · Analytics marts</p>
    </div>
    """, unsafe_allow_html=True)

    # Architecture
    heading("01 · Medallion Architecture", "Logical stages of the project pipeline.")

    stages = [
        ("BRONZE", "Raw ingestion", "BIXI CSV · Weather JSON", "#d69b55"),
        ("SILVER", "Clean & standardize", "Schema adapters · Quality gates · Parquet", "#aebdce"),
        ("GOLD", "Business-ready marts", "Daily · Hourly · Station · Weather", "#e8bd55"),
        ("SERVING", "Analytics interface", "Streamlit · Interactive visualizations", "#55dbc9"),
    ]

    cols = st.columns(4)
    for col, (name, desc, detail, color) in zip(cols, stages):
        with col:
            st.markdown(f"""
            <div class="kpi" style="border-top:4px solid {color};min-height:170px">
              <div class="eyebrow" style="color:{color}">{name}</div>
              <div style="font-size:1.1rem;font-weight:800;margin-top:12px">{desc}</div>
              <div style="color:#9db6d0;font-size:.82rem;margin-top:10px">{detail}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div class="panel">
      <center style="font-size:1.05rem;font-weight:800">
        BRONZE &nbsp; → &nbsp; SILVER &nbsp; → &nbsp; GOLD &nbsp; → &nbsp; SERVING
      </center>
      <center style="color:#9db6d0;font-size:.8rem;margin-top:8px">
        Logical data lineage — stages represent the project design, not a live execution trace.
      </center>
    </div>
    """, unsafe_allow_html=True)

    # Storage inventory
    heading("02 · Gold Storage Inventory", "Live table inventory from Neon PostgreSQL.")
    st.caption("Connected to the cloud-hosted Gold database.")

    inventory = []
    for name, frame in tables.items():
        if not isinstance(frame, pd.DataFrame):
            continue
        inventory.append({
            "Table": name,
            "Rows": inventory_row_count(name, frame),
            "Columns": inventory_column_count(name, frame),
            "Storage": "Neon PostgreSQL"
        })

    inv = pd.DataFrame(inventory)
    if not inv.empty:
        c1, c2, c3 = st.columns(3)
        with c1:
            kpi("DATABASE TABLES", fmt(len(inv)), "Discovered tables")
        with c2:
            kpi("TOTAL ROWS", fmt(inv["Rows"].sum()), "Loaded records")
        with c3:
            kpi("TOTAL COLUMNS", fmt(inv["Columns"].sum()), "Across all tables")

        fig = px.bar(
            inv.sort_values("Rows"),
            x="Rows", y="Table", orientation="h",
            color="Rows",
            color_continuous_scale=["#28516e", "#55dbc9"],
            title="Records per database table"
        )
        make_chart(fig, 390)
        st.dataframe(inv, use_container_width=True, hide_index=True)

    # Quality monitoring
    heading("03 · Quality & Schema Operations",
            "Operational metadata available from the database.")

    op1, op2 = st.columns(2)
    with op1:
        st.markdown("#### Data Quality Results")
        if not dq.empty:
            st.metric("Recorded checks", fmt(len(dq)))
            status_col = find_col(dq, ["status", "result", "outcome"])
            if status_col:
                summary = (
                    dq[status_col].fillna("Unknown")
                    .astype(str).value_counts()
                    .rename_axis("Status").reset_index(name="Count")
                )
                fig = px.pie(
                    summary, names="Status", values="Count",
                    hole=.58, title="Quality result distribution",
                    color_discrete_sequence=["#55dbc9", "#65a8ff", "#e7ad55", "#b28cff"]
                )
                make_chart(fig, 330)
            st.dataframe(dq, use_container_width=True, hide_index=True)
        else:
            st.info("No quality result records found.")

    with op2:
        st.markdown("#### Schema Registry")
        if not registry.empty:
            st.metric("Registry entries", fmt(len(registry)))
            st.dataframe(registry, use_container_width=True, hide_index=True)
        else:
            st.info("No schema registry records found.")

    # Data dictionary
    heading("04 · Data Dictionary", "Inspect the columns available in each table.")
    selected_table = st.selectbox("Choose a database table", list(tables.keys()))
    selected_df = tables[selected_table]
    dictionary = pd.DataFrame({
        "Column": selected_df.columns,
        "Data type": [str(x) for x in selected_df.dtypes],
        "Missing values": [int(selected_df[x].isna().sum()) for x in selected_df.columns]
    })
    st.dataframe(dictionary, use_container_width=True, hide_index=True)

    # Data engineering principles
    heading("05 · Engineering Principles")
    principles = [
        ("Schema evolution", "Adapters handle differences between BIXI source eras."),
        ("Data quality", "Quality checks help identify invalid or incomplete records."),
        ("Idempotency", "Repeated Gold loads were tested for stable table counts."),
        ("Drift monitoring", "Season comparisons examine changes in distributions and volume."),
        ("Reproducibility", "Python dependencies and Docker configuration package the dashboard."),
        ("Limitations", "See LIMITATIONS.md for interpretation boundaries and additional data needs.")
    ]
    for title, description in principles:
        st.markdown(
            f'<div class="panel" style="margin-bottom:9px">'
            f'<b style="color:#65dfd0">{title}</b><br>'
            f'<span style="color:#b6c9dd">{description}</span></div>',
            unsafe_allow_html=True
        )

# ---------- RIDE TRENDS ----------
elif page == "Ride Trends":
    heading("📈 Ride Trends", "Explore daily ride volumes and seasonal comparisons.")
    if daily.empty:
        st.warning("Daily Gold mart is empty.")
    else:
        d = daily.copy()
        if daily_season:
            seasons = ["All"] + sorted(d[daily_season].dropna().astype(str).unique())
            selected = st.selectbox("Select season / year", seasons)
            if selected != "All":
                d = d[d[daily_season].astype(str) == selected]
        if daily_date and daily_rides:
            d[daily_date] = pd.to_datetime(d[daily_date], errors="coerce")
            d[daily_rides] = num(d[daily_rides])
            d = d.dropna(subset=[daily_date, daily_rides]).sort_values(daily_date)
            fig = px.line(
                d, x=daily_date, y=daily_rides,
                color_discrete_sequence=["#55dbc9"],
                title="Daily rides over time"
            )
            fig.update_traces(line_width=3, fill="tozeroy",
                              fillcolor="rgba(85,219,201,.10)")
            make_chart(fig, 440)
            monthly = d.set_index(daily_date).resample("MS")[daily_rides].sum().reset_index()
            fig2 = px.bar(monthly, x=daily_date, y=daily_rides,
                          color_discrete_sequence=["#659fff"],
                          title="Monthly ride totals")
            make_chart(fig2, 360)
        st.dataframe(d, use_container_width=True, hide_index=True)

# ---------- HOURLY ----------
elif page == "Hourly Mobility":
    heading("🕒 Hourly Mobility", "Understand when BIXI activity is concentrated.")
    if hourly.empty:
        st.warning("Hourly Gold mart is empty.")
    else:
        h = hourly.copy()
        hour = find_col(h, ["hour", "hour_of_day"])
        value = find_col(h, ["ride_count", "total_rides", "rides_count", "rides"])
        group = find_col(h, ["season", "year"])
        if hour and value:
            h[value] = num(h[value])
            fig = px.bar(
                h, x=hour, y=value, color=group if group else None,
                barmode="group",
                color_discrete_sequence=["#55dbc9","#65a8ff","#b28cff"],
                title="Hourly ride distribution"
            )
            make_chart(fig, 440)
            if group:
                pivot = h.pivot_table(index=hour, columns=group, values=value,
                                      aggfunc="sum").reset_index()
                st.markdown("#### Hourly comparison")
                st.dataframe(pivot, use_container_width=True, hide_index=True)
        else:
            st.info("Could not identify hour and ride-count columns.")
        with st.expander("View hourly source data"):
            st.dataframe(h, use_container_width=True, hide_index=True)

# ---------- STATIONS ----------
elif page == "Station Intelligence":
    heading("📍 Station Intelligence", "Explore station-level activity.")
    if stations.empty:
        st.warning("Station-day Gold mart is empty.")
    else:
        s = stations.copy()
        station = find_col(s, ["station_key"])
        value = find_col(s, ["ride_count"])
        if station and value:
            s[value] = num(s[value])
            top = (s.groupby(station, dropna=False)[value]
                   .sum().nlargest(20).reset_index()
                   .sort_values(value))
            fig = px.bar(
                top, x=value, y=station, orientation="h",
                color=value, color_continuous_scale=["#24506c","#55dbc9"],
                title="Top 20 stations by recorded activity"
            )
            make_chart(fig, 620)
        else:
            st.info("Station or ride-count columns could not be identified. Showing source records.")
        with st.expander("View top-20 station aggregates"):
            st.dataframe(s, use_container_width=True, hide_index=True)
            st.caption(
                f"Top 20 stations by combined arrivals and departures. "
                f"The complete station-day mart contains {fmt(station_count)} records."
            )

# ---------- WEATHER ----------
elif page == "Weather Insights":
    heading("🌦️ Weather Insights", "Explore daily weather observations.")
    if weather.empty:
        st.warning("Weather Gold mart is empty.")
    else:
        w = weather.copy()
        date = find_col(w, ["date", "weather_date", "day"])
        temp = find_col(w, ["temp_mean_c", "mean_temp", "temperature"])
        if temp:
            w[temp] = num(w[temp])
        if date and temp:
            w[date] = pd.to_datetime(w[date], errors="coerce")
            w = w.dropna(subset=[date, temp]).sort_values(date)
            fig = px.area(
                w, x=date, y=temp,
                color_discrete_sequence=["#65a8ff"],
                title="Daily mean temperature (°C)"
            )
            make_chart(fig, 420)
            fig2 = px.histogram(
                w, x=temp, nbins=25,
                color_discrete_sequence=["#b28cff"],
                title="Temperature distribution"
            )
            make_chart(fig2, 340)
        else:
            st.info("Weather date or temperature columns could not be identified.")
        st.dataframe(w, use_container_width=True, hide_index=True)

# ---------- QUALITY ----------
elif page == "Data Quality":
    heading("🛡️ Data Quality & Monitoring",
            "Operational records from pipeline quality checks and schema registration.")
    c = st.columns(3)
    with c[0]: kpi("DQ RESULTS", fmt(len(dq)), "Recorded operational checks")
    with c[1]: kpi("SCHEMA ENTRIES", fmt(len(registry)), "Schema registry records")
    with c[2]: kpi("GOLD MARTS", fmt(4), "Daily · hourly · station · weather")

    if not dq.empty:
        st.markdown("#### Data quality results")
        st.dataframe(dq, use_container_width=True, hide_index=True)
    else:
        st.info("No DQ result records found.")

    if not registry.empty:
        st.markdown("#### Schema registry")
        st.dataframe(registry, use_container_width=True, hide_index=True)

    st.markdown("#### Available tables")
    st.dataframe(
        pd.DataFrame({
            "Table": [name for name, x in tables.items() if isinstance(x, pd.DataFrame)],
            "Rows": [inventory_row_count(name, x) for name, x in tables.items()
                      if isinstance(x, pd.DataFrame)]
        }),
        use_container_width=True, hide_index=True
    )

# ---------- FOOTER ----------
st.divider()
st.markdown(
    "<center style='color:#8ba8c5'>"
    "VANIER COLLEGE · DATA ENGINEERING<br>"
    "Designed and developed by <b>Abdelhafid Masmi</b> "
    "· Instructor: <b>Steve Ataky, Ph.D.</b><br>"
    "Local Docker demonstration · Vanier College"
    "</center>",
    unsafe_allow_html=True
)
