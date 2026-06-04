import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import io

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ToTo Lottery Dashboard",
    page_icon="🎰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* ── Base & Background ── */
    .stApp {
        background: linear-gradient(135deg, #060818 0%, #0d0f2b 40%, #0a1628 70%, #0d0820 100%);
        background-attachment: fixed;
    }
    .main { background: transparent; }
    .block-container { padding-top: 1.2rem; padding-bottom: 2rem; }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d0f2b 0%, #130d2e 50%, #0a1628 100%) !important;
        border-right: 1px solid rgba(124, 131, 253, 0.25);
        box-shadow: 4px 0 30px rgba(124, 131, 253, 0.12);
    }
    [data-testid="stSidebar"] .stMarkdown h2 {
        background: linear-gradient(90deg, #a78bfa, #38bdf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 1.4rem !important;
        font-weight: 800 !important;
    }
    [data-testid="stSidebar"] hr { border-color: rgba(124,131,253,0.3) !important; }

    /* Sidebar slider accent */
    [data-testid="stSlider"] [data-baseweb="slider"] div[role="slider"] {
        background: linear-gradient(135deg, #7c83fd, #38bdf8) !important;
        box-shadow: 0 0 10px rgba(124,131,253,0.7) !important;
    }
    [data-testid="stSlider"] [data-baseweb="slider"] [data-testid="stTickBar"] {
        background: rgba(124,131,253,0.25) !important;
    }

    /* ── KPI Cards ── */
    .kpi-card {
        background: rgba(255,255,255,0.04);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 18px;
        padding: 22px 16px;
        text-align: center;
        position: relative;
        overflow: hidden;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    .kpi-card::before {
        content: "";
        position: absolute;
        inset: 0;
        border-radius: 18px;
        padding: 1.5px;
        background: linear-gradient(135deg, #7c83fd, #06b6d4, #ec4899);
        -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        -webkit-mask-composite: xor;
        mask-composite: exclude;
        opacity: 0.7;
    }
    .kpi-card:hover {
        transform: translateY(-4px) scale(1.02);
        box-shadow: 0 12px 40px rgba(124,131,253,0.35), 0 0 20px rgba(6,182,212,0.2);
    }
    .kpi-card-1 { box-shadow: 0 4px 24px rgba(124,131,253,0.25); }
    .kpi-card-2 { box-shadow: 0 4px 24px rgba(236,72,153,0.25); }
    .kpi-card-3 { box-shadow: 0 4px 24px rgba(16,185,129,0.25); }
    .kpi-card-4 { box-shadow: 0 4px 24px rgba(6,182,212,0.25); }
    .kpi-card-5 { box-shadow: 0 4px 24px rgba(168,85,247,0.25); }

    .kpi-value {
        font-size: 2rem; font-weight: 800;
        background: linear-gradient(135deg, #a78bfa, #38bdf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.02em;
    }
    .kpi-value-2 { background: linear-gradient(135deg, #f472b6, #fb923c) !important; -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    .kpi-value-3 { background: linear-gradient(135deg, #34d399, #06b6d4) !important; -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    .kpi-value-4 { background: linear-gradient(135deg, #38bdf8, #818cf8) !important; -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    .kpi-value-5 { background: linear-gradient(135deg, #c084fc, #f472b6) !important; -webkit-background-clip: text; -webkit-text-fill-color: transparent; }

    .kpi-label {
        font-size: 0.72rem; color: #94a3b8; margin-top: 6px;
        text-transform: uppercase; letter-spacing: 0.1em; font-weight: 600;
    }
    .kpi-delta { font-size: 0.85rem; color: #34d399; margin-top: 4px; }

    /* ── Section Headers ── */
    .section-header {
        font-size: 1.15rem; font-weight: 700;
        padding: 10px 14px 10px 16px;
        margin: 28px 0 14px 0;
        border-radius: 10px;
        background: rgba(255,255,255,0.04);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255,255,255,0.08);
        position: relative;
        overflow: hidden;
    }
    .section-header::before {
        content: "";
        position: absolute;
        left: 0; top: 0; bottom: 0;
        width: 4px;
        border-radius: 10px 0 0 10px;
    }
    .sh-purple { color: #c4b5fd; }
    .sh-purple::before { background: linear-gradient(180deg, #7c83fd, #a78bfa); box-shadow: 0 0 12px #7c83fd; }
    .sh-cyan   { color: #67e8f9; }
    .sh-cyan::before   { background: linear-gradient(180deg, #06b6d4, #38bdf8); box-shadow: 0 0 12px #06b6d4; }
    .sh-pink   { color: #f9a8d4; }
    .sh-pink::before   { background: linear-gradient(180deg, #ec4899, #f472b6); box-shadow: 0 0 12px #ec4899; }
    .sh-emerald{ color: #6ee7b7; }
    .sh-emerald::before{ background: linear-gradient(180deg, #10b981, #34d399); box-shadow: 0 0 12px #10b981; }
    .sh-blue   { color: #93c5fd; }
    .sh-blue::before   { background: linear-gradient(180deg, #3b82f6, #60a5fa); box-shadow: 0 0 12px #3b82f6; }
    .sh-amber  { color: #fcd34d; }
    .sh-amber::before  { background: linear-gradient(180deg, #f59e0b, #fbbf24); box-shadow: 0 0 12px #f59e0b; }
    .sh-rose   { color: #fca5a5; }
    .sh-rose::before   { background: linear-gradient(180deg, #ef4444, #f87171); box-shadow: 0 0 12px #ef4444; }
    .sh-violet { color: #d8b4fe; }
    .sh-violet::before { background: linear-gradient(180deg, #8b5cf6, #a78bfa); box-shadow: 0 0 12px #8b5cf6; }

    /* ── Headings ── */
    h1 {
        background: linear-gradient(90deg, #a78bfa 0%, #38bdf8 50%, #ec4899 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 900 !important;
        letter-spacing: -0.03em;
    }
    h2, h3 { color: #e2e8f0 !important; }

    /* ── Metrics ── */
    .stMetric {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(124,131,253,0.2);
        border-radius: 12px;
        padding: 12px !important;
        backdrop-filter: blur(8px);
    }
    .stMetric label { color: #94a3b8 !important; font-size: 0.75rem !important; text-transform: uppercase; letter-spacing: 0.06em; }
    [data-testid="metric-container"] [data-testid="stMetricValue"] { color: #a78bfa !important; font-weight: 800 !important; }

    /* ── Download Button ── */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #7c83fd 0%, #06b6d4 50%, #ec4899 100%) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
        padding: 0.6rem 1.8rem !important;
        box-shadow: 0 4px 20px rgba(124,131,253,0.45), 0 0 30px rgba(6,182,212,0.2) !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
        letter-spacing: 0.03em !important;
    }
    .stDownloadButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 32px rgba(124,131,253,0.6), 0 0 40px rgba(236,72,153,0.3) !important;
    }

    /* ── Expander ── */
    [data-testid="stExpander"] {
        background: rgba(255,255,255,0.03) !important;
        border: 1px solid rgba(124,131,253,0.2) !important;
        border-radius: 14px !important;
        backdrop-filter: blur(8px);
    }
    [data-testid="stExpander"] summary {
        color: #c4b5fd !important;
        font-weight: 600 !important;
    }

    /* ── Dataframe ── */
    [data-testid="stDataFrame"] {
        border: 1px solid rgba(124,131,253,0.2) !important;
        border-radius: 12px !important;
        overflow: hidden;
    }

    /* ── Selectbox / Multiselect ── */
    [data-baseweb="select"] {
        border-radius: 10px !important;
    }
    [data-baseweb="select"] > div {
        background: rgba(255,255,255,0.05) !important;
        border-color: rgba(124,131,253,0.35) !important;
    }

    /* ── Divider ── */
    hr { border-color: rgba(124,131,253,0.2) !important; }

    /* ── Caption ── */
    .stCaption, [data-testid="stCaptionContainer"] p {
        color: #94a3b8 !important;
    }

    /* ── General text visibility ── */
    p, span, div, label, li {
        color: #e2e8f0;
    }
    /* Markdown prose */
    .stMarkdown p, .stMarkdown li, .stMarkdown span {
        color: #cbd5e1 !important;
        font-size: 0.95rem;
        line-height: 1.6;
    }
    /* Bold/italic inside markdown */
    .stMarkdown strong { color: #f1f5f9 !important; font-weight: 700; }
    .stMarkdown em     { color: #a5b4fc !important; }

    /* Dashboard main title subtitle line */
    [data-testid="stMarkdownContainer"] > p {
        color: #94a3b8 !important;
        font-size: 0.92rem;
    }

    /* Slider labels & values */
    [data-testid="stSlider"] label,
    [data-testid="stSlider"] [data-testid="stWidgetLabel"] p {
        color: #c4b5fd !important;
        font-weight: 600 !important;
        font-size: 0.88rem !important;
    }
    [data-testid="stSlider"] [data-testid="stThumbValue"],
    [data-testid="stSlider"] .st-emotion-cache-1dp5vir {
        color: #38bdf8 !important;
        font-weight: 700 !important;
    }

    /* Selectbox labels */
    [data-testid="stSelectbox"] label,
    [data-testid="stSelectbox"] [data-testid="stWidgetLabel"] p {
        color: #c4b5fd !important;
        font-weight: 600 !important;
        font-size: 0.88rem !important;
    }
    /* Selectbox selected text */
    [data-baseweb="select"] [data-baseweb="tag"],
    [data-baseweb="select"] span {
        color: #e2e8f0 !important;
    }

    /* Multiselect label */
    [data-testid="stMultiSelect"] label,
    [data-testid="stMultiSelect"] [data-testid="stWidgetLabel"] p {
        color: #c4b5fd !important;
        font-weight: 600 !important;
    }

    /* Date input label */
    [data-testid="stDateInput"] label,
    [data-testid="stDateInput"] [data-testid="stWidgetLabel"] p {
        color: #c4b5fd !important;
        font-weight: 600 !important;
        font-size: 0.88rem !important;
    }

    /* Expander text */
    [data-testid="stExpander"] p,
    [data-testid="stExpander"] span,
    [data-testid="stExpander"] div {
        color: #cbd5e1 !important;
    }

    /* Success / info / warning / error messages */
    [data-testid="stAlert"] p { color: #0f172a !important; }

    /* Dataframe header & cell text */
    [data-testid="stDataFrame"] th,
    [data-testid="stDataFrame"] td {
        color: #e2e8f0 !important;
    }

    /* Metric value & label (extra reinforcement) */
    [data-testid="metric-container"] [data-testid="stMetricValue"] div {
        color: #a78bfa !important;
        font-weight: 800 !important;
    }
    [data-testid="metric-container"] label {
        color: #94a3b8 !important;
        font-size: 0.72rem !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }

    /* Sidebar text */
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] div {
        color: #cbd5e1 !important;
    }
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
        color: #c4b5fd !important;
        font-weight: 600 !important;
    }

    /* ── Plotly chart container glow ── */
    [data-testid="stPlotlyChart"] {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.07);
        box-shadow: 0 4px 30px rgba(0,0,0,0.4);
    }
</style>
""", unsafe_allow_html=True)

# ── Load Data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("ToTo.csv")
    # Deduplicate column names (add _2, _3 suffix to duplicates)
    cols = pd.Series(df.columns)
    for dup in cols[cols.duplicated()].unique():
        mask = cols == dup
        cols[mask] = [dup if i == 0 else f"{dup}_{i+1}"
                      for i, _ in enumerate(mask[mask].index)]
    df.columns = cols
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df = df.sort_values("Date").reset_index(drop=True)
    return df

df = load_data()

# ── Column classification ─────────────────────────────────────────────────────
num_cols = df.select_dtypes(include=np.number).columns.tolist()
cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
date_cols = df.select_dtypes(include="datetime").columns.tolist()

winning_nums = [c for c in df.columns if "Winning Number" in str(c) or (str(c).strip().isdigit() and int(str(c).strip()) <= 6)]
division_winners = [c for c in df.columns if "Winners" in str(c)]
division_prizes  = [c for c in df.columns if "Prize" in str(c)]

PALETTE = ["#7c83fd","#06b6d4","#ec4899","#10b981","#f59e0b","#8b5cf6","#f87171","#34d399","#38bdf8","#fbbf24"]

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎰 ToTo Dashboard")
    st.markdown("---")

    # Date range filter
    if df["Date"].notna().any():
        min_date = df["Date"].min().date()
        max_date = df["Date"].max().date()
        date_range = st.date_input(
            "📅 Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )
    else:
        date_range = None

    st.markdown("---")

    # Odd/Even filter
    if "Odd" in df.columns:
        odd_range = st.slider("Odd Numbers Range", 0, int(df["Odd"].max()), (0, int(df["Odd"].max())))
    if "Even" in df.columns:
        even_range = st.slider("Even Numbers Range", 0, int(df["Even"].max()), (0, int(df["Even"].max())))

    st.markdown("---")

    # Division winners chart selector
    selected_div = st.selectbox("📊 Division for Winner Analysis", division_winners, index=0)
    selected_prize_div = st.selectbox("💰 Division for Prize Analysis", division_prizes, index=0)

    st.markdown("---")
    st.caption("Data: Singapore ToTo Lottery")

# ── Apply filters ─────────────────────────────────────────────────────────────
dff = df.copy()
if date_range and len(date_range) == 2:
    dff = dff[(dff["Date"].dt.date >= date_range[0]) & (dff["Date"].dt.date <= date_range[1])]
if "Odd" in dff.columns:
    dff = dff[(dff["Odd"] >= odd_range[0]) & (dff["Odd"] <= odd_range[1])]
if "Even" in dff.columns:
    dff = dff[(dff["Even"] >= even_range[0]) & (dff["Even"] <= even_range[1])]

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("# 🎰 ToTo Lottery Analytics Dashboard")
st.markdown(f"*Analysing **{len(dff):,}** draws | Filtered from {len(df):,} total records*")
st.markdown("---")

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 1 — DATASET OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════════
with st.expander("📋 Dataset Overview", expanded=True):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Rows", f"{len(dff):,}")
    c2.metric("Total Columns", len(dff.columns))
    c3.metric("Numeric Columns", len(num_cols))
    c4.metric("Date Columns", len(date_cols))
    st.dataframe(dff.dtypes.reset_index().rename(columns={"index": "Column", 0: "Type"}), use_container_width=True, height=200)

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 2 — KPI CARDS
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header sh-purple">📊 KPI Metrics</div>', unsafe_allow_html=True)

k1, k2, k3, k4, k5 = st.columns(5)

with k1:
    total_draws = len(dff)
    st.markdown(f'<div class="kpi-card kpi-card-1"><div class="kpi-value">{total_draws:,}</div><div class="kpi-label">Total Draws</div></div>', unsafe_allow_html=True)

with k2:
    if "Division 1 Winners" in dff.columns:
        jackpot_draws = int(dff["Division 1 Winners"].fillna(0).gt(0).sum())
        st.markdown(f'<div class="kpi-card kpi-card-2"><div class="kpi-value kpi-value-2">{jackpot_draws:,}</div><div class="kpi-label">Jackpot Draws</div></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="kpi-card kpi-card-2"><div class="kpi-value kpi-value-2">—</div><div class="kpi-label">Jackpot Draws</div></div>', unsafe_allow_html=True)

with k3:
    if "Division 1 Prize" in dff.columns:
        avg_prize = dff["Division 1 Prize"].dropna().mean()
        st.markdown(f'<div class="kpi-card kpi-card-3"><div class="kpi-value kpi-value-3">${avg_prize:,.0f}</div><div class="kpi-label">Avg Div1 Prize</div></div>', unsafe_allow_html=True)

with k4:
    if "Odd" in dff.columns:
        avg_odd = dff["Odd"].mean()
        st.markdown(f'<div class="kpi-card kpi-card-4"><div class="kpi-value kpi-value-4">{avg_odd:.1f}</div><div class="kpi-label">Avg Odd Count</div></div>', unsafe_allow_html=True)

with k5:
    if "Division 7 Winners" in dff.columns:
        avg_7 = dff["Division 7 Winners"].dropna().mean()
        st.markdown(f'<div class="kpi-card kpi-card-5"><div class="kpi-value kpi-value-5">{avg_7:,.0f}</div><div class="kpi-label">Avg Div7 Winners</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 3 — CORRELATION HEATMAP
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header sh-cyan">🔥 Correlation Heatmap</div>', unsafe_allow_html=True)

corr_cols = [c for c in num_cols if dff[c].nunique() > 2][:20]
corr_matrix = dff[corr_cols].corr()

fig_corr = go.Figure(go.Heatmap(
    z=corr_matrix.values,
    x=corr_matrix.columns,
    y=corr_matrix.index,
    colorscale=[[0,"#ec4899"],[0.25,"#8b5cf6"],[0.5,"#0f172a"],[0.75,"#06b6d4"],[1,"#34d399"]],
    zmid=0,
    text=np.round(corr_matrix.values, 2),
    texttemplate="%{text}",
    textfont={"size": 8},
    hovertemplate="%{x} × %{y}: %{z:.2f}<extra></extra>",
))
fig_corr.update_layout(
    template="plotly_dark",
    height=520,
    margin=dict(l=10, r=10, t=30, b=10),
    xaxis=dict(tickfont=dict(size=9)),
    yaxis=dict(tickfont=dict(size=9)),
)
st.plotly_chart(fig_corr, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 4 — DISTRIBUTION ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header sh-blue">📈 Distribution Analysis</div>', unsafe_allow_html=True)

wn_cols = [c for c in df.columns if "Winning Number" in str(c)] + [str(i) for i in range(2, 7) if str(i) in df.columns]
wn_cols = [c for c in wn_cols if c in dff.columns]

if wn_cols:
    all_nums = dff[wn_cols].values.flatten()
    all_nums = all_nums[~np.isnan(all_nums.astype(float))]
    fig_hist = go.Figure()
    fig_hist.add_trace(go.Histogram(
        x=all_nums,
        nbinsx=49,
        name="Number Frequency",
        marker_color="#7c83fd",
        marker_line=dict(color="#06b6d4", width=0.4),
        opacity=0.85,
    ))
    fig_hist.update_layout(
        template="plotly_dark",
        title="Winning Number Frequency Distribution (1–49)",
        xaxis_title="Ball Number",
        yaxis_title="Frequency",
        height=360,
        bargap=0.05,
        margin=dict(l=10, r=10, t=40, b=10),
    )
    st.plotly_chart(fig_hist, use_container_width=True)

# Odd vs Even distribution
col_a, col_b = st.columns(2)
with col_a:
    if "Odd" in dff.columns and "Even" in dff.columns:
        fig_box = go.Figure()
        fig_box.add_trace(go.Box(y=dff["Odd"].dropna(), name="Odd", marker_color="#ec4899", line_color="#f472b6"))
        fig_box.add_trace(go.Box(y=dff["Even"].dropna(), name="Even", marker_color="#06b6d4", line_color="#38bdf8"))
        fig_box.update_layout(
            template="plotly_dark",
            title="Odd vs Even Numbers — Box Plot",
            height=340,
            margin=dict(l=10, r=10, t=40, b=10),
        )
        st.plotly_chart(fig_box, use_container_width=True)

with col_b:
    if " 1-10" in dff.columns:
        range_cols = [c for c in [" 1-10", " 11-20", " 21-30", " 31-40", " 41-50"] if c in dff.columns]
        range_means = dff[range_cols].mean()
        fig_bar = go.Figure(go.Bar(
            x=[c.strip() for c in range_means.index],
            y=range_means.values,
            marker=dict(
                color=["#7c83fd","#06b6d4","#ec4899","#10b981","#f59e0b"],
                line=dict(color="rgba(255,255,255,0.15)", width=1),
            ),
        ))
        fig_bar.update_layout(
            template="plotly_dark",
            title="Average Numbers Drawn per Range",
            height=340,
            margin=dict(l=10, r=10, t=40, b=10),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 5 — CATEGORICAL ANALYSIS (Odd/Even breakdown pie)
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header sh-pink">🥧 Categorical Analysis</div>', unsafe_allow_html=True)

c_pie1, c_pie2 = st.columns(2)

with c_pie1:
    if "Odd" in dff.columns:
        odd_counts = dff["Odd"].value_counts().sort_index()
        fig_pie1 = px.pie(
            values=odd_counts.values,
            names=odd_counts.index.astype(str),
            title="Distribution of Odd Number Counts",
            color_discrete_sequence=["#7c83fd","#a78bfa","#06b6d4","#38bdf8","#ec4899","#f472b6","#10b981","#34d399"],
            hole=0.35,
        )
        fig_pie1.update_layout(template="plotly_dark", height=360, margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(fig_pie1, use_container_width=True)

with c_pie2:
    if " 1-10" in dff.columns:
        range_cols2 = [c for c in [" 1-10", " 11-20", " 21-30", " 31-40", " 41-50"] if c in dff.columns]
        total_per_range = dff[range_cols2].sum()
        fig_pie2 = px.pie(
            values=total_per_range.values,
            names=[c.strip() for c in total_per_range.index],
            title="Total Balls Drawn per Number Range",
            color_discrete_sequence=["#ec4899","#7c83fd","#06b6d4","#10b981","#f59e0b"],
            hole=0.35,
        )
        fig_pie2.update_layout(template="plotly_dark", height=360, margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(fig_pie2, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 6 — FEATURE RELATIONSHIPS (Scatter)
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header sh-emerald">🔗 Feature Relationships</div>', unsafe_allow_html=True)

sc1, sc2 = st.columns(2)

with sc1:
    _x_col = "Division 7 Winners"
    # If the selected division IS Division 7 Winners, fall back to Div 6
    if selected_div == _x_col:
        _x_col = next((c for c in division_winners if c != selected_div), None)
    if selected_div in dff.columns and _x_col and _x_col in dff.columns:
        sc_data = dff[[selected_div, _x_col]].dropna().copy()
        fig_sc1 = px.scatter(
            sc_data,
            x=_x_col,
            y=selected_div,
            color=selected_div,
            color_continuous_scale=[[0,"#7c83fd"],[0.5,"#06b6d4"],[1,"#10b981"]],
            title=f"{selected_div} vs {_x_col}",
            opacity=0.65,
            size_max=6,
        )
        fig_sc1.update_layout(template="plotly_dark", height=380, margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(fig_sc1, use_container_width=True)

with sc2:
    if "Odd" in dff.columns and "Even" in dff.columns:
        fig_sc2 = px.scatter(
            dff.dropna(subset=["Odd", "Even"]),
            x="Odd",
            y="Even",
            color="Odd",
            color_continuous_scale=[[0,"#ec4899"],[0.5,"#8b5cf6"],[1,"#06b6d4"]],
            title="Odd vs Even Count per Draw",
            opacity=0.55,
        )
        fig_sc2.update_layout(template="plotly_dark", height=380, margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(fig_sc2, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 7 — DIVISION WINNERS OVER TIME
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header sh-violet">📅 Division Winners Over Time</div>', unsafe_allow_html=True)

if selected_div in dff.columns and "Date" in dff.columns:
    time_data = dff[["Date", selected_div]].dropna()
    fig_time = px.bar(
        time_data,
        x="Date",
        y=selected_div,
        title=f"{selected_div} Over Time",
        color=selected_div,
        color_continuous_scale=[[0,"#7c83fd"],[0.5,"#06b6d4"],[1,"#10b981"]],
    )
    fig_time.update_layout(template="plotly_dark", height=360, margin=dict(l=10, r=10, t=40, b=10))
    st.plotly_chart(fig_time, use_container_width=True)

# Prize trend
if selected_prize_div in dff.columns and "Date" in dff.columns:
    prize_data = dff[["Date", selected_prize_div]].dropna()
    fig_prize = px.line(
        prize_data,
        x="Date",
        y=selected_prize_div,
        title=f"{selected_prize_div} Over Time",
        color_discrete_sequence=["#10b981"],
    )
    fig_prize.update_layout(template="plotly_dark", height=320, margin=dict(l=10, r=10, t=40, b=10))
    st.plotly_chart(fig_prize, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 8 — MISSING VALUE ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header sh-amber">🕳️ Missing Value Analysis</div>', unsafe_allow_html=True)

missing = dff.isnull().sum()
missing = missing[missing > 0].sort_values(ascending=False)

if len(missing) > 0:
    fig_miss = go.Figure(go.Bar(
        x=missing.values,
        y=missing.index,
        orientation="h",
        marker=dict(
            color=missing.values,
            colorscale=[[0,"#8b5cf6"],[0.5,"#ec4899"],[1,"#ef4444"]],
            showscale=True,
        ),
        text=[f"{v} ({v/len(dff)*100:.1f}%)" for v in missing.values],
        textposition="outside",
    ))
    fig_miss.update_layout(
        template="plotly_dark",
        title="Missing Values per Column",
        xaxis_title="Count",
        height=max(300, len(missing) * 28),
        margin=dict(l=10, r=80, t=40, b=10),
    )
    st.plotly_chart(fig_miss, use_container_width=True)
else:
    st.success("✅ No missing values in the filtered dataset.")

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 9 — OUTLIER DETECTION (IQR-based box plots)
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header sh-rose">🔍 Outlier Detection</div>', unsafe_allow_html=True)

outlier_cols = [c for c in division_winners if c in dff.columns][:6]

if outlier_cols:
    fig_out = go.Figure()
    for i, col in enumerate(outlier_cols):
        fig_out.add_trace(go.Box(
            y=dff[col].dropna(),
            name=col,
            marker_color=PALETTE[i % len(PALETTE)],
            boxmean="sd",
        ))
    fig_out.update_layout(
        template="plotly_dark",
        title="Division Winners — Outlier Detection (Box Plots with SD)",
        height=400,
        margin=dict(l=10, r=10, t=40, b=10),
    )
    st.plotly_chart(fig_out, use_container_width=True)

    # IQR summary table
    iqr_rows = []
    for col in outlier_cols:
        s = dff[col].dropna()
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        outliers = ((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum()
        iqr_rows.append({"Column": col, "Q1": round(q1,1), "Q3": round(q3,1), "IQR": round(iqr,1), "Outliers": int(outliers)})
    st.dataframe(pd.DataFrame(iqr_rows), use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 10 — RAW DATA EXPLORER + DOWNLOAD
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header sh-cyan">🗃️ Raw Data Explorer</div>', unsafe_allow_html=True)

rows_to_show = st.slider("Rows to display", 10, min(500, len(dff)), 50, step=10)
cols_to_show = st.multiselect("Select columns", options=dff.columns.tolist(), default=dff.columns[:10].tolist())

if cols_to_show:
    st.dataframe(dff[cols_to_show].head(rows_to_show), use_container_width=True, height=400)
else:
    st.dataframe(dff.head(rows_to_show), use_container_width=True, height=400)

# Download button
@st.cache_data
def convert_csv(data):
    return data.to_csv(index=False).encode("utf-8")

csv_bytes = convert_csv(dff)
st.download_button(
    label="⬇️ Download Filtered Data as CSV",
    data=csv_bytes,
    file_name="toto_filtered.csv",
    mime="text/csv",
)

st.markdown("---")
st.caption("🎰 ToTo Lottery Dashboard · Built with Streamlit & Plotly")
