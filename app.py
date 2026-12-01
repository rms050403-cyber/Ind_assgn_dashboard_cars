from pathlib import Path
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ==============================================================================
# 1. PAGE CONFIG & SECRETARÍA DE ECONOMÍA INSTITUTIONAL PALETTE
# ==============================================================================
st.set_page_config(
    page_title="Mexican Light-Vehicle Industry | RAIAVL Monitor",
    page_icon="🇲🇽",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Institutional gob.mx/se Colorblind-Safe Palette + Highlight Gray
SE_GUINDA = "#8B1E3F"          # Primary Highlight (Crimson)
SE_GUINDA_DARK = "#591026"
SE_VERDE = "#1B7A63"           # Secondary Highlight (Teal)
SE_VERDE_DARK = "#104C3E"
SE_DORADO = "#B38A36"          # Benchmark / Reference Accent (Gold)
SE_OXFORD = "#3B5978"          # Secondary Domestic Accent (Oxford Blue)
SE_SLATE = "#64748B"
SE_GRAY_MUTED = "#CBD5E1"      # Muted Gray for Non-Focal Bars
SE_GRAY_MID = "#94A3B8"        # Medium Gray for Secondary Stacked Segments
SE_GRAY_SUBTLE = "#E2E8F0"     # Light Gray for Baseline Stacked Segments
SE_BG = "#F6F7F9"
SE_CARD = "#FFFFFF"
SE_TEXT = "#161A1D"

MONTH_NAMES = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
    7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec",
}

MONTH_TEXT_MAP = {
    "ENE": 1, "JAN": 1,
    "FEB": 2,
    "MAR": 3,
    "ABR": 4, "APR": 4,
    "MAY": 5,
    "JUN": 6,
    "JUL": 7,
    "AGO": 8, "AUG": 8,
    "SEP": 9, "SET": 9,
    "OCT": 10,
    "NOV": 11,
    "DIC": 12, "DEC": 12,
}

# ==============================================================================
# 2. CUSTOM INSTITUTIONAL CSS
# ==============================================================================
st.markdown(
    f"""
    <style>
        .stApp {{
            background-color: {SE_BG};
            color: {SE_TEXT};
        }}
        .hero-banner {{
            background: linear-gradient(120deg, {SE_GUINDA_DARK} 0%, {SE_GUINDA} 65%, #731834 100%);
            padding: 1.5rem 2rem;
            border-radius: 12px;
            color: #FFFFFF;
            margin-bottom: 1.25rem;
            border-bottom: 4px solid {SE_DORADO};
            box-shadow: 0 4px 14px rgba(22, 26, 29, 0.08);
        }}
        .hero-kicker {{
            font-size: 0.78rem;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: #F3E5AB;
            font-weight: 700;
            margin-bottom: 0.25rem;
        }}
        .hero-title {{
            font-size: 1.75rem;
            font-weight: 800;
            margin: 0;
            line-height: 1.2;
        }}
        .hero-subtitle {{
            font-size: 0.95rem;
            color: #F1F5F9;
            margin-top: 0.4rem;
            margin-bottom: 0;
        }}
        .kpi-card {{
            background-color: {SE_CARD};
            border-radius: 10px;
            padding: 1rem 1.2rem;
            border-left: 4px solid {SE_GUINDA};
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }}
        .kpi-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 16px rgba(15, 23, 42, 0.09);
        }}
        .kpi-card.verde {{
            border-left-color: {SE_VERDE};
        }}
        .kpi-card.oxford {{
            border-left-color: {SE_OXFORD};
        }}
        .kpi-label {{
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: {SE_SLATE};
            margin-bottom: 0.25rem;
        }}
        .kpi-value {{
            font-size: 1.65rem;
            font-weight: 800;
            color: {SE_TEXT};
            line-height: 1.15;
        }}
        .kpi-delta {{
            font-size: 0.82rem;
            font-weight: 600;
            margin-top: 0.3rem;
        }}
        .delta-pos {{ color: {SE_VERDE}; }}
        .delta-neg {{ color: {SE_GUINDA}; }}
        .delta-neu {{ color: {SE_SLATE}; }}
        .insight-box {{
            background-color: {SE_CARD};
            border-left: 4px solid {SE_DORADO};
            padding: 0.85rem 1.1rem;
            border-radius: 8px;
            font-size: 0.92rem;
            color: {SE_TEXT};
            margin-bottom: 1rem;
            box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
        }}
        .policy-card {{
            background-color: {SE_CARD};
            border: 1px solid #E2E8F0;
            border-top: 4px solid {SE_VERDE};
            border-radius: 10px;
            padding: 1rem 1.1rem;
            height: 100%;
        }}
        .policy-card.alert {{
            border-top-color: {SE_GUINDA};
        }}
        .policy-card.gold {{
            border-top-color: {SE_DORADO};
        }}
        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
            background-color: transparent;
            padding-bottom: 0.25rem;
        }}
        .stTabs [data-baseweb="tab"] {{
            background-color: {SE_CARD};
            border-radius: 999px;
            padding: 0.45rem 1rem;
            font-weight: 600;
            font-size: 0.86rem;
            color: {SE_SLATE};
            border: 1px solid #E2E8F0;
        }}
        .stTabs [aria-selected="true"] {{
            background-color: {SE_GUINDA} !important;
            color: #FFFFFF !important;
            border-color: {SE_GUINDA} !important;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ==============================================================================
# 3. DATA LOADING & GRAIN-SAFE DEDUPLICATION
# ==============================================================================
def parse_month_value(val):
    if pd.isna(val):
        return np.nan
    s = str(val).strip().upper()
    if not s:
        return np.nan
    try:
        m = int(float(s))
        return m if 1 <= m <= 12 else np.nan
    except ValueError:
        pass
    for prefix, num in MONTH_TEXT_MAP.items():
        if s.startswith(prefix) or prefix in s:
            return num
    return np.nan


def clean_segment(seg: str) -> str:
    s = str(seg).strip().upper()
    if "SUV" in s or "UTILIT" in s:
        return "SUVs"
    if "PICK" in s or "CAMIONETA" in s:
        return "Pickups"
    if "SUBCOMPACTO" in s:
        return "Subcompacts"
    if "COMPACTO" in s:
        return "Compacts"
    if "LUJO" in s or "DEPORTIVO" in s:
        return "Luxury / Sports"
    return "Minivans / Other"


@st.cache_data(show_spinner="Loading INEGI RAIAVL historical dataset (2005–2026)...")
def load_raiavl_data():
    candidates = [
        Path("dataset_final_raiavl.csv.gz"),
        Path("dataset_final_raiavl.csv"),
        Path("data/dataset_final_raiavl.csv.gz"),
        Path("data/dataset_final_raiavl.csv"),
    ]
    data_path = next((p for p in candidates if p.exists()), None)
    if data_path is None:
        st.error(
            "Could not find `dataset_final_raiavl.csv` or `dataset_final_raiavl.csv.gz` in the repository root."
        )
        st.stop()

    df = pd.read_csv(data_path, low_memory=False)
    df.columns = [c.strip().upper() for c in df.columns]

    if "AÑO" in df.columns and "ANIO" not in df.columns:
        df = df.rename(columns={"AÑO": "ANIO"})

    for col in ["UNI_VEH_PRODUCCION", "UNI_VEH_VENTAS", "UNI_VEH_EXPORTACION"]:
        if col not in df.columns:
            df[col] = 0
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["ANIO"] = pd.to_numeric(df["ANIO"], errors="coerce")
    df["MES"] = df["MES"].apply(parse_month_value)
    df = df.dropna(subset=["ANIO", "MES"]).copy()

    if df.empty:
        st.error("Unable to parse ANIO and MES columns from `dataset_final_raiavl.csv`.")
        st.stop()

    df["ANIO"] = df["ANIO"].astype(int)
    df["MES"] = df["MES"].astype(int)

    for text_col, fallback in [
        ("MARCA", "UNKNOWN"),
        ("MODELO", "UNKNOWN"),
        ("SEGMENTO", "OTHER"),
        ("PAIS_DESTINO", "UNSPECIFIED"),
    ]:
        if text_col not in df.columns:
            df[text_col] = fallback
        df[text_col] = df[text_col].fillna(fallback).astype(str).str.strip()

    df["SEG_CLEAN"] = df["SEGMENTO"].apply(clean_segment)
    return df


df_raw = load_raiavl_data()

max_year = int(df_raw["ANIO"].max())
prev_year = max_year - 1
max_month_latest = int(df_raw.loc[df_raw["ANIO"] == max_year, "MES"].max())
ytd_span_label = f"Jan–{MONTH_NAMES.get(max_month_latest, max_month_latest)}"

# ==============================================================================
# 4. SIDEBAR CONTROLS
# ==============================================================================
with st.sidebar:
    st.markdown("### RAIAVL Strategic Filters")
    ytd_only = st.toggle(
        f"Match {ytd_span_label} YTD",
        value=True,
        help="Aligns every historical year to the same Jan–Oct/latest month window for apples-to-apples comparison.",
    )

    min_year = int(df_raw["ANIO"].min())
    default_start = max(min_year, 2005)
    year_range = st.slider(
        "Historical Window",
        min_value=min_year,
        max_value=max_year,
        value=(default_start, max_year),
    )

    all_brands = sorted(df_raw["MARCA"].unique().tolist())
    sel_brands = st.multiselect(
        "Automaker (MARCA)",
        options=all_brands,
        default=[],
        placeholder="All automakers",
    )

    all_segments = ["SUVs", "Pickups", "Compacts", "Subcompacts", "Luxury / Sports", "Minivans / Other"]
    available_segments = [s for s in all_segments if s in df_raw["SEG_CLEAN"].unique()]
    sel_segments = st.multiselect(
        "Vehicle Segment",
        options=available_segments,
        default=[],
        placeholder="All vehicle segments",
    )

    all_dests = sorted(df_raw["PAIS_DESTINO"].unique().tolist())
    sel_dests = st.multiselect(
        "Export Destination",
        options=all_dests,
        default=[],
        placeholder="All destinations",
    )

# Apply filters
df_filt = df_raw[
    (df_raw["ANIO"] >= year_range[0]) & (df_raw["ANIO"] <= year_range[1])
].copy()

if ytd_only:
    df_filt = df_filt[df_filt["MES"] <= max_month_latest]
if sel_brands:
    df_filt = df_filt[df_filt["MARCA"].isin(sel_brands)]
if sel_segments:
    df_filt = df_filt[df_filt["SEG_CLEAN"].isin(sel_segments)]

if df_filt.empty:
    st.warning("No records match the current filter selection.")
    st.stop()

# Grain-exact aggregation tables:
# 1) Production & Domestic Retail grain: (ANIO, MES, MARCA, MODELO, SEG_CLEAN)
df_prod_sales = (
    df_filt.groupby(["ANIO", "MES", "MARCA", "MODELO", "SEG_CLEAN"], as_index=False)
    .agg(
        PRODUCCION=("UNI_VEH_PRODUCCION", "max"),
        VENTAS=("UNI_VEH_VENTAS", "max"),
    )
)

# 2) Export grain: (ANIO, MES, MARCA, MODELO, SEG_CLEAN, PAIS_DESTINO)
df_exp_base = df_filt.copy()
if sel_dests:
    df_exp_base = df_exp_base[df_exp_base["PAIS_DESTINO"].isin(sel_dests)]

df_exp = (
    df_exp_base.groupby(
        ["ANIO", "MES", "MARCA", "MODELO", "SEG_CLEAN", "PAIS_DESTINO"], as_index=False
    )
    .agg(EXPORTACION=("UNI_VEH_EXPORTACION", "sum"))
)
df_exp["IS_USA"] = df_exp["PAIS_DESTINO"].str.upper().isin(
    ["ESTADOS UNIDOS", "E.U.A.", "USA", "UNITED STATES", "EE.UU."]
)

# ==============================================================================
# 5. HERO BANNER & TOP KPI STRIP
# ==============================================================================
period_label = f"{ytd_span_label} YTD" if ytd_only else "Full Year"

st.markdown(
    f"""
    <div class="hero-banner">
        <div class="hero-kicker">Secretaría de Economía · INEGI RAIAVL Industrial Intelligence</div>
        <h1 class="hero-title">Mexican Light-Vehicle Industry: Tariff Exposure & Structural Split</h1>
        <p class="hero-subtitle">
            Historical platform diagnostics ({year_range[0]}–{max_year}) · Active window: <b>{period_label}</b> ·
            Focused visual hierarchy highlighting key benchmarks and focal segments
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


def period_totals(yr: int):
    ps = df_prod_sales[df_prod_sales["ANIO"] == yr]
    ex = df_exp[df_exp["ANIO"] == yr]
    prod = ps["PRODUCCION"].sum()
    suv_prod = ps.loc[ps["SEG_CLEAN"] == "SUVs", "PRODUCCION"].sum()
    usa_exp = ex.loc[ex["IS_USA"], "EXPORTACION"].sum()
    non_usa_exp = ex.loc[~ex["IS_USA"], "EXPORTACION"].sum()
    tot_exp = usa_exp + non_usa_exp
    return prod, suv_prod, usa_exp, non_usa_exp, tot_exp


prod_curr, suv_curr, usa_curr, non_usa_curr, exp_curr = period_totals(max_year)
prod_prev, suv_prev, usa_prev, non_usa_prev, exp_prev = period_totals(prev_year)


def pct_delta(curr: float, prev: float) -> str:
    if prev <= 0:
        return "No prior baseline"
    d = (curr - prev) / prev * 100
    sign = "+" if d >= 0 else ""
    return f"{sign}{d:.1f}% vs {prev_year}"


usa_share = (usa_curr / exp_curr * 100) if exp_curr > 0 else 0.0
non_usa_share = (non_usa_curr / exp_curr * 100) if exp_curr > 0 else 0.0
suv_share = (suv_curr / prod_curr * 100) if prod_curr > 0 else 0.0

k1, k2, k3, k4 = st.columns(4)
with k1:
    d_class = "delta-pos" if prod_curr >= prod_prev else "delta-neg"
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{ytd_span_label} {max_year} YTD Assembly</div>
            <div class="kpi-value">{prod_curr:,.0f}</div>
            <div class="kpi-delta {d_class}">{pct_delta(prod_curr, prod_prev)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k2:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">U.S.-Bound Exports</div>
            <div class="kpi-value">{usa_curr:,.0f}</div>
            <div class="kpi-delta delta-neu">{usa_share:.1f}% of total exports ({max_year})</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k3:
    d_class_nu = "delta-pos" if non_usa_curr >= non_usa_prev else "delta-neg"
    st.markdown(
        f"""
        <div class="kpi-card verde">
            <div class="kpi-label">Non-U.S. Exports</div>
            <div class="kpi-value">{non_usa_curr:,.0f}</div>
            <div class="kpi-delta {d_class_nu}">{non_usa_share:.1f}% · {pct_delta(non_usa_curr, non_usa_prev)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k4:
    st.markdown(
        f"""
        <div class="kpi-card oxford">
            <div class="kpi-label">SUV Assembly Share</div>
            <div class="kpi-value">{suv_share:.1f}%</div>
            <div class="kpi-delta delta-neu">{suv_curr:,.0f} SUV units in {max_year}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<div style='height: 0.85rem;'></div>", unsafe_allow_html=True)


def apply_clean_layout(fig: go.Figure, height: int = 380, margin_r: int = 35) -> go.Figure:
    fig.update_layout(
        template="simple_white",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", color=SE_TEXT, size=12),
        margin=dict(l=12, r=margin_r, t=44, b=28),
        hoverlabel=dict(bgcolor="#FFFFFF", font_size=12, font_color=SE_TEXT),
    )
    return fig


# ==============================================================================
# 6. FIVE STORYTELLING CHAPTERS (TABS)
# ==============================================================================
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "01 · Production & Segment Pivot",
        "02 · U.S. vs. Global Trade",
        "03 · Domestic Split & Peer Benchmark",
        "04 · Seasonality & Shock Matrix",
        "05 · Tariff Waterfall & Policy Levers",
    ]
)

# ------------------------------------------------------------------------------
# TAB 1: PRODUCTION & SEGMENT PIVOT
# ------------------------------------------------------------------------------
with tab1:
    st.markdown(
        f"""
        <div class="insight-box">
            <b>Executive Takeaway:</b> Following the 2009 and 2020 external shocks, Mexican assembly capacity
            pivoted structurally toward <b>SUVs and Pickups</b>. Historical baseline bars are muted in gray to
            anchor focus on <b>{prev_year}</b> and <b>{max_year}</b>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_a, col_b = st.columns([1.1, 1.05])

    # Chart 1A: Annual Light-Vehicle Assembly (Gray baseline; prev_year in Teal, max_year in Guinda)
    with col_a:
        ann_prod = (
            df_prod_sales.groupby("ANIO", as_index=False)["PRODUCCION"]
            .sum()
            .sort_values("ANIO")
        )
        bar_colors = []
        bar_labels = []
        for y, v in zip(ann_prod["ANIO"], ann_prod["PRODUCCION"]):
            if y == max_year:
                bar_colors.append(SE_GUINDA)
                bar_labels.append(f"<b>{v / 1e6:.2f}M</b>")
            elif y == prev_year:
                bar_colors.append(SE_VERDE)
                bar_labels.append(f"<b>{v / 1e6:.2f}M</b>")
            else:
                bar_colors.append(SE_GRAY_MUTED)
                bar_labels.append("")

        fig_1a = go.Figure(
            go.Bar(
                x=ann_prod["ANIO"].astype(str),
                y=ann_prod["PRODUCCION"],
                marker_color=bar_colors,
                text=bar_labels,
                textposition="outside",
                textfont=dict(size=11, color=SE_TEXT),
                hovertemplate="<b>%{x}</b><br>Assembly: %{y:,.0f} units<extra></extra>",
            )
        )
        for shock_yr, shock_txt in [(2009, "2009 Financial Crisis"), (2020, "2020 COVID-19 Shock")]:
            if shock_yr in ann_prod["ANIO"].values:
                shock_val = ann_prod.loc[ann_prod["ANIO"] == shock_yr, "PRODUCCION"].iloc[0]
                fig_1a.add_annotation(
                    x=str(shock_yr),
                    y=shock_val,
                    text=shock_txt,
                    showarrow=True,
                    arrowhead=2,
                    ax=0,
                    ay=-28,
                    font=dict(size=10, color=SE_SLATE),
                )

        fig_1a.update_layout(
            title=dict(text=f"Annual Light-Vehicle Assembly ({period_label})", font=dict(size=14)),
            showlegend=False,
            xaxis=dict(title="", tickangle=-45),
            yaxis=dict(title="Assembled Units", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_1a, height=390), use_container_width=True)

    # Chart 1B: Assembly Mix by Vehicle Segment (Stacked Bar with Unit / Percentage toggle)
    with col_b:
        mix_mode = st.radio(
            "Segment Mix Display",
            options=["Percentage Mix (%)", "Unit Volume"],
            horizontal=True,
            label_visibility="collapsed",
        )
        seg_yr = (
            df_prod_sales.groupby(["ANIO", "SEG_CLEAN"], as_index=False)["PRODUCCION"]
            .sum()
        )
        seg_totals = seg_yr.groupby("ANIO")["PRODUCCION"].transform("sum")
        seg_yr["SHARE"] = np.where(seg_totals > 0, seg_yr["PRODUCCION"] / seg_totals * 100, 0)

        seg_order = [
            "SUVs",
            "Pickups",
            "Compacts",
            "Subcompacts",
            "Luxury / Sports",
            "Minivans / Other",
        ]
        # Highlight focal segments (SUVs & Pickups) in color; mute legacy segments in gray shades
        seg_palette = {
            "SUVs": SE_VERDE,
            "Pickups": SE_GUINDA,
            "Compacts": SE_GRAY_MID,
            "Subcompacts": SE_GRAY_MUTED,
            "Luxury / Sports": SE_GRAY_SUBTLE,
            "Minivans / Other": "#F1F5F9",
        }

        fig_1b = go.Figure()
        is_pct = mix_mode == "Percentage Mix (%)"
        for seg_name in seg_order:
            sub = seg_yr[seg_yr["SEG_CLEAN"] == seg_name].sort_values("ANIO")
            if sub.empty:
                continue
            y_vals = sub["SHARE"] if is_pct else sub["PRODUCCION"]
            labels_seg = [
                (f"<b>{sh:.0f}%</b>" if is_pct else f"<b>{u / 1e6:.2f}M</b>")
                if (seg_name == "SUVs" and yr == max_year)
                else ""
                for yr, sh, u in zip(sub["ANIO"], sub["SHARE"], sub["PRODUCCION"])
            ]
            fig_1b.add_trace(
                go.Bar(
                    name=seg_name,
                    x=sub["ANIO"].astype(str),
                    y=y_vals,
                    marker_color=seg_palette[seg_name],
                    text=labels_seg,
                    textposition="inside",
                    textfont=dict(color="#FFFFFF", size=11),
                    hovertemplate=(
                        f"<b>{seg_name} (%{{x}})</b><br>"
                        + ("Share: %{y:.1f}%<extra></extra>" if is_pct else "Units: %{y:,.0f}<extra></extra>")
                    ),
                )
            )

        fig_1b.update_layout(
            barmode="stack",
            title=dict(text="Assembly Mix by Vehicle Segment", font=dict(size=14)),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(size=10)),
            xaxis=dict(title="", tickangle=-45),
            yaxis=dict(
                title="Share of Assembly (%)" if is_pct else "Assembled Units",
                range=[0, 100] if is_pct else None,
                showgrid=True,
                gridcolor="#ECEFF3",
            ),
        )
        st.plotly_chart(apply_clean_layout(fig_1b, height=358), use_container_width=True)

    col_c, col_d = st.columns([1.0, 1.1])

    # Chart 1C: YoY Assembly Growth by Segment (Highlight focal segments; gray for others; dashed gold industry line)
    with col_c:
        seg_comp = (
            df_prod_sales[df_prod_sales["ANIO"].isin([prev_year, max_year])]
            .groupby(["SEG_CLEAN", "ANIO"], as_index=False)["PRODUCCION"]
            .sum()
            .pivot(index="SEG_CLEAN", columns="ANIO", values="PRODUCCION")
            .fillna(0)
            .reset_index()
        )
        if prev_year not in seg_comp.columns:
            seg_comp[prev_year] = 0.0
        if max_year not in seg_comp.columns:
            seg_comp[max_year] = 0.0

        seg_comp = seg_comp[seg_comp[prev_year] > 0].copy()
        seg_comp["YOY"] = (seg_comp[max_year] - seg_comp[prev_year]) / seg_comp[prev_year] * 100
        seg_comp = seg_comp.sort_values("YOY", ascending=False)

        total_yoy = ((prod_curr - prod_prev) / prod_prev * 100) if prod_prev > 0 else 0.0
        focal_segs = {"SUVs", "Pickups"}

        yoy_colors = []
        yoy_labels = []
        for seg_n, val in zip(seg_comp["SEG_CLEAN"], seg_comp["YOY"]):
            if seg_n in focal_segs:
                yoy_colors.append(SE_VERDE if val >= 0 else SE_GUINDA)
                yoy_labels.append(f"<b>{val:+.1f}%</b>")
            else:
                yoy_colors.append(SE_GRAY_MUTED)
                yoy_labels.append("")

        fig_1c = go.Figure(
            go.Bar(
                x=seg_comp["SEG_CLEAN"],
                y=seg_comp["YOY"],
                marker_color=yoy_colors,
                text=yoy_labels,
                textposition="outside",
                textfont=dict(size=11),
                hovertemplate="<b>%{x}</b><br>YoY Growth: %{y:+.1f}%<extra></extra>",
            )
        )
        fig_1c.add_hline(y=0, line_width=1, line_color=SE_SLATE)
        fig_1c.add_hline(
            y=total_yoy,
            line_dash="dash",
            line_width=2,
            line_color=SE_DORADO,
            annotation_text=f"Total Industry Pace ({total_yoy:+.1f}%)",
            annotation_position="top right",
            annotation_font=dict(color=SE_DORADO, size=11),
        )
        fig_1c.update_layout(
            title=dict(
                text=f"YoY Assembly Growth by Segment ({max_year} vs. {prev_year})",
                font=dict(size=14),
            ),
            showlegend=False,
            xaxis=dict(title=""),
            yaxis=dict(title="YoY Change (%)", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_1c, height=380), use_container_width=True)

    # Chart 1D: Top 10 Assembled Nameplates (Descending Horizontal Bar, Top 3 in Guinda, rest Gray)
    with col_d:
        latest_models = (
            df_prod_sales[df_prod_sales["ANIO"] == max_year]
            .groupby(["MARCA", "MODELO"], as_index=False)["PRODUCCION"]
            .sum()
            .sort_values("PRODUCCION", ascending=False)
            .head(10)
        )
        latest_models["NAMEPLATE"] = latest_models["MARCA"] + " · " + latest_models["MODELO"]
        top3_set = set(latest_models["NAMEPLATE"].head(3))

        m_colors = [
            SE_GUINDA if lbl in top3_set else SE_GRAY_MUTED
            for lbl in latest_models["NAMEPLATE"]
        ]
        m_labels = [
            f"<b>{val:,.0f}</b>" if lbl in top3_set else ""
            for lbl, val in zip(latest_models["NAMEPLATE"], latest_models["PRODUCCION"])
        ]

        fig_1d = go.Figure(
            go.Bar(
                x=latest_models["PRODUCCION"],
                y=latest_models["NAMEPLATE"],
                orientation="h",
                marker_color=m_colors,
                text=m_labels,
                textposition="outside",
                textfont=dict(size=11, color=SE_GUINDA_DARK),
                hovertemplate="<b>%{y}</b><br>Assembled: %{x:,.0f} units<extra></extra>",
            )
        )
        fig_1d.update_layout(
            title=dict(
                text=f"Top 10 Assembled Nameplates ({period_label} {max_year})",
                font=dict(size=14),
            ),
            showlegend=False,
            yaxis=dict(autorange="reversed", title=""),
            xaxis=dict(title="Assembled Units", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_1d, height=380, margin_r=65), use_container_width=True)


# ------------------------------------------------------------------------------
# TAB 2: U.S. VS. GLOBAL TRADE
# ------------------------------------------------------------------------------
with tab2:
    st.markdown(
        f"""
        <div class="insight-box">
            <b>USMCA Trade Concentration:</b> Over 80% of Mexican light-vehicle exports ship to the
            <b>United States</b>. Expanding secondary corridors to Canada, Europe, and Latin America mitigates
            bilateral tariff exposure without sacrificing plant utilization.
        </div>
        """,
        unsafe_allow_html=True,
    )

    t2_c1, t2_c2 = st.columns([1.1, 1.0])

    # Chart 2A: Export Trajectory: U.S. vs. Rest of World
    with t2_c1:
        exp_yr = (
            df_exp.groupby(["ANIO", "IS_USA"], as_index=False)["EXPORTACION"]
            .sum()
            .sort_values("ANIO")
        )
        usa_df = exp_yr[exp_yr["IS_USA"]]
        non_usa_df = exp_yr[~exp_yr["IS_USA"]]

        fig_2a = go.Figure()
        fig_2a.add_trace(
            go.Scatter(
                x=usa_df["ANIO"],
                y=usa_df["EXPORTACION"],
                mode="lines+markers",
                name="United States",
                line=dict(color=SE_GUINDA, width=3),
                marker=dict(size=6),
                hovertemplate="<b>U.S. (%{x})</b><br>Exports: %{y:,.0f}<extra></extra>",
            )
        )
        fig_2a.add_trace(
            go.Scatter(
                x=non_usa_df["ANIO"],
                y=non_usa_df["EXPORTACION"],
                mode="lines+markers",
                name="Rest of World",
                line=dict(color=SE_VERDE, width=3),
                marker=dict(size=6),
                hovertemplate="<b>Rest of World (%{x})</b><br>Exports: %{y:,.0f}<extra></extra>",
            )
        )
        fig_2a.update_layout(
            title=dict(text=f"Export Trajectory: U.S. vs. Rest of World ({period_label})", font=dict(size=14)),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
            xaxis=dict(title=""),
            yaxis=dict(title="Exported Units", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_2a, height=380), use_container_width=True)

    # Chart 2B: Top Non-U.S. Destinations (Top 3 highlighted in Teal, rest in Gray)
    with t2_c2:
        non_usa_dests = (
            df_exp[(df_exp["ANIO"] == max_year) & (~df_exp["IS_USA"])]
            .groupby("PAIS_DESTINO", as_index=False)["EXPORTACION"]
            .sum()
            .sort_values("EXPORTACION", ascending=False)
            .head(10)
        )
        top3_dests = set(non_usa_dests["PAIS_DESTINO"].head(3))
        d_colors = [
            SE_VERDE if d in top3_dests else SE_GRAY_MUTED
            for d in non_usa_dests["PAIS_DESTINO"]
        ]
        d_labels = [
            f"<b>{v:,.0f}</b>" if d in top3_dests else ""
            for d, v in zip(non_usa_dests["PAIS_DESTINO"], non_usa_dests["EXPORTACION"])
        ]

        fig_2b = go.Figure(
            go.Bar(
                x=non_usa_dests["EXPORTACION"],
                y=non_usa_dests["PAIS_DESTINO"],
                orientation="h",
                marker_color=d_colors,
                text=d_labels,
                textposition="outside",
                textfont=dict(size=11, color=SE_VERDE_DARK),
                hovertemplate="<b>%{y}</b><br>Exports: %{x:,.0f} units<extra></extra>",
            )
        )
        fig_2b.update_layout(
            title=dict(text=f"Top Non-U.S. Destinations ({period_label} {max_year})", font=dict(size=14)),
            showlegend=False,
            yaxis=dict(autorange="reversed", title=""),
            xaxis=dict(title="Exported Units", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_2b, height=380, margin_r=65), use_container_width=True)

    # Chart 2C: Automaker Tariff Exposure Matrix
    oem_exp = (
        df_exp[df_exp["ANIO"] == max_year]
        .groupby(["MARCA", "IS_USA"], as_index=False)["EXPORTACION"]
        .sum()
        .pivot(index="MARCA", columns="IS_USA", values="EXPORTACION")
        .fillna(0)
        .reset_index()
    )
    if True not in oem_exp.columns:
        oem_exp[True] = 0.0
    if False not in oem_exp.columns:
        oem_exp[False] = 0.0

    oem_exp["TOTAL_EXP"] = oem_exp[True] + oem_exp[False]
    oem_exp = oem_exp[oem_exp["TOTAL_EXP"] > 0].copy()
    oem_exp["USA_PCT"] = oem_exp[True] / oem_exp["TOTAL_EXP"] * 100
    oem_exp["RISK_COLOR"] = np.where(oem_exp["USA_PCT"] >= 80, SE_GUINDA, SE_VERDE)

    fig_2c = go.Figure(
        go.Scatter(
            x=oem_exp["TOTAL_EXP"],
            y=oem_exp["USA_PCT"],
            mode="markers+text",
            text=oem_exp["MARCA"],
            textposition="top center",
            textfont=dict(size=10),
            marker=dict(
                size=np.clip(np.sqrt(oem_exp["TOTAL_EXP"]) / 16, 10, 42),
                color=oem_exp["RISK_COLOR"],
                opacity=0.88,
                line=dict(width=1.5, color="#FFFFFF"),
            ),
            hovertemplate=(
                "<b>%{text}</b><br>"
                "Total Exports: %{x:,.0f}<br>"
                "U.S. Share: %{y:.1f}%<extra></extra>"
            ),
        )
    )
    fig_2c.add_hline(
        y=80,
        line_dash="dash",
        line_color=SE_GUINDA,
        annotation_text="High Tariff Exposure Threshold (80% U.S. Share)",
        annotation_position="bottom right",
    )
    fig_2c.update_layout(
        title=dict(text=f"Automaker Tariff Exposure Matrix ({period_label} {max_year})", font=dict(size=14)),
        xaxis=dict(title="Total Export Volume (Units)", showgrid=True, gridcolor="#ECEFF3"),
        yaxis=dict(title="U.S. Export Share (%)", range=[0, 108], showgrid=True, gridcolor="#ECEFF3"),
    )
    st.plotly_chart(apply_clean_layout(fig_2c, height=390), use_container_width=True)


# ------------------------------------------------------------------------------
# TAB 3: DOMESTIC SPLIT & PEER BENCHMARK
# ------------------------------------------------------------------------------
with tab3:
    st.markdown(
        f"""
        <div class="insight-box">
            <b>Export vs. Domestic Market Orientation:</b> Export-led segments (SUVs and Pickups) channel
            over 85% of output abroad, whereas compact and subcompact platforms anchor domestic retail supply.
        </div>
        """,
        unsafe_allow_html=True,
    )

    t3_c1, t3_c2 = st.columns([1.05, 1.05])

    # Chart 3A: Export vs. Domestic Orientation by Segment (Stacked Bar; highlight focal segments, mute others)
    with t3_c1:
        seg_sales = (
            df_prod_sales[df_prod_sales["ANIO"] == max_year]
            .groupby("SEG_CLEAN", as_index=False)["VENTAS"]
            .sum()
        )
        seg_exp = (
            df_exp[df_exp["ANIO"] == max_year]
            .groupby("SEG_CLEAN", as_index=False)["EXPORTACION"]
            .sum()
        )
        seg_orient = pd.merge(seg_exp, seg_sales, on="SEG_CLEAN", how="outer").fillna(0)
        seg_orient["TOTAL"] = seg_orient["EXPORTACION"] + seg_orient["VENTAS"]
        seg_orient = seg_orient[seg_orient["TOTAL"] > 0].sort_values("TOTAL", ascending=False)

        focal_orient = {"SUVs", "Pickups"}
        exp_seg_colors = [SE_GUINDA if s in focal_orient else SE_GRAY_MID for s in seg_orient["SEG_CLEAN"]]
        dom_seg_colors = [SE_OXFORD if s in focal_orient else SE_GRAY_SUBTLE for s in seg_orient["SEG_CLEAN"]]
        exp_seg_labels = [
            f"<b>{v / 1e3:.0f}k</b>" if s in focal_orient else ""
            for s, v in zip(seg_orient["SEG_CLEAN"], seg_orient["EXPORTACION"])
        ]

        fig_3a = go.Figure()
        fig_3a.add_trace(
            go.Bar(
                name="Exports (Focal: SUVs & Pickups)",
                x=seg_orient["SEG_CLEAN"],
                y=seg_orient["EXPORTACION"],
                marker_color=exp_seg_colors,
                text=exp_seg_labels,
                textposition="inside",
                textfont=dict(color="#FFFFFF", size=10),
                hovertemplate="<b>%{x}</b><br>Exports: %{y:,.0f}<extra></extra>",
            )
        )
        fig_3a.add_trace(
            go.Bar(
                name="Domestic Retail Sales",
                x=seg_orient["SEG_CLEAN"],
                y=seg_orient["VENTAS"],
                marker_color=dom_seg_colors,
                hovertemplate="<b>%{x}</b><br>Domestic Retail: %{y:,.0f}<extra></extra>",
            )
        )
        fig_3a.update_layout(
            barmode="stack",
            title=dict(text=f"Export vs. Domestic Orientation ({period_label} {max_year})", font=dict(size=14)),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=10)),
            xaxis=dict(title=""),
            yaxis=dict(title="Units", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_3a, height=390), use_container_width=True)

    # Chart 3B: Domestic Retail Sales by Automaker (Top 3 in Guinda, ranks 4-10 in Gray)
    with t3_c2:
        dom_oem = (
            df_prod_sales[df_prod_sales["ANIO"] == max_year]
            .groupby("MARCA", as_index=False)["VENTAS"]
            .sum()
            .sort_values("VENTAS", ascending=False)
            .head(10)
        )
        top3_retail = set(dom_oem["MARCA"].head(3))
        r_colors = [
            SE_GUINDA if b in top3_retail else SE_GRAY_MUTED
            for b in dom_oem["MARCA"]
        ]
        r_labels = [
            f"<b>{v:,.0f}</b>" if b in top3_retail else ""
            for b, v in zip(dom_oem["MARCA"], dom_oem["VENTAS"])
        ]

        fig_3b = go.Figure(
            go.Bar(
                x=dom_oem["VENTAS"],
                y=dom_oem["MARCA"],
                orientation="h",
                marker_color=r_colors,
                text=r_labels,
                textposition="outside",
                textfont=dict(size=11, color=SE_GUINDA_DARK),
                hovertemplate="<b>%{y}</b><br>Domestic Retail: %{x:,.0f} units<extra></extra>",
            )
        )
        fig_3b.update_layout(
            title=dict(text=f"Domestic Retail Sales by Automaker ({period_label} {max_year})", font=dict(size=14)),
            showlegend=False,
            yaxis=dict(autorange="reversed", title=""),
            xaxis=dict(title="Retail Units Sold", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_3b, height=390, margin_r=65), use_container_width=True)

    # Chart 3C: Head-to-Head Benchmark
    st.markdown("#### Head-to-Head Automaker Benchmark")
    oem_rank_list = (
        df_prod_sales[df_prod_sales["ANIO"] == max_year]
        .groupby("MARCA", as_index=False)["PRODUCCION"]
        .sum()
        .sort_values("PRODUCCION", ascending=False)["MARCA"]
        .tolist()
    )
    if len(oem_rank_list) >= 2:
        h1, h2 = st.columns(2)
        with h1:
            peer_a = st.selectbox("Automaker A (Primary)", options=oem_rank_list, index=0)
        with h2:
            peer_b = st.selectbox("Automaker B (Benchmark)", options=oem_rank_list, index=1)

        ps_all = (
            df_prod_sales[df_prod_sales["ANIO"] == max_year]
            .groupby("MARCA", as_index=False)
            .agg(PRODUCCION=("PRODUCCION", "sum"), VENTAS=("VENTAS", "sum"))
        )
        ps_all = ps_all[(ps_all["PRODUCCION"] > 0) | (ps_all["VENTAS"] > 0)].copy()

        peer_colors = []
        peer_sizes = []
        peer_labels = []
        for m in ps_all["MARCA"]:
            if m == peer_a:
                peer_colors.append(SE_GUINDA)
                peer_sizes.append(16)
                peer_labels.append(f"<b>{m}</b>")
            elif m == peer_b:
                peer_colors.append(SE_VERDE)
                peer_sizes.append(16)
                peer_labels.append(f"<b>{m}</b>")
            else:
                peer_colors.append(SE_GRAY_MUTED)
                peer_sizes.append(9)
                peer_labels.append("")

        fig_3c = go.Figure(
            go.Scatter(
                x=ps_all["PRODUCCION"],
                y=ps_all["VENTAS"],
                mode="markers+text",
                text=peer_labels,
                textposition="top center",
                customdata=ps_all["MARCA"],
                marker=dict(
                    size=peer_sizes,
                    color=peer_colors,
                    line=dict(width=1, color="#FFFFFF"),
                ),
                hovertemplate="<b>%{customdata}</b><br>Assembly: %{x:,.0f}<br>Domestic Retail: %{y:,.0f}<extra></extra>",
            )
        )
        fig_3c.update_layout(
            title=dict(
                text=f"Head-to-Head Benchmark: {peer_a} vs. {peer_b} ({period_label} {max_year})",
                font=dict(size=14),
            ),
            xaxis=dict(title="Mexican Assembly Volume (Units)", showgrid=True, gridcolor="#ECEFF3"),
            yaxis=dict(title="Domestic Retail Sales (Units)", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_3c, height=360), use_container_width=True)


# ------------------------------------------------------------------------------
# TAB 4: SEASONALITY & SHOCK MATRIX
# ------------------------------------------------------------------------------
with tab4:
    st.markdown(
        f"""
        <div class="insight-box">
            <b>Monthly Cadence & Operational Continuity:</b> Summer retooling shutdowns (July) and year-end
            plant closures (December) define baseline seasonality. Tracking cumulative YTD assembly shows whether
            <b>{max_year}</b> holds pace against <b>{prev_year}</b>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    t4_c1, t4_c2 = st.columns([1.15, 1.0])

    # Chart 4A: Monthly Assembly Seasonality Heatmap
    with t4_c1:
        hm_df = (
            df_prod_sales[df_prod_sales["ANIO"] >= max(min_year, max_year - 11)]
            .groupby(["ANIO", "MES"], as_index=False)["PRODUCCION"]
            .sum()
        )
        piv_hm = hm_df.pivot(index="ANIO", columns="MES", values="PRODUCCION").sort_index()
        x_months = [MONTH_NAMES[m] for m in piv_hm.columns]

        fig_4a = go.Figure(
            go.Heatmap(
                z=piv_hm.values,
                x=x_months,
                y=piv_hm.index.astype(str),
                colorscale=[[0.0, "#F8FAFC"], [0.5, SE_OXFORD], [1.0, SE_GUINDA]],
                colorbar=dict(title="Units"),
                hovertemplate="<b>%{y} · %{x}</b><br>Assembly: %{z:,.0f}<extra></extra>",
            )
        )
        fig_4a.update_layout(
            title=dict(text="Monthly Assembly Seasonality Heatmap", font=dict(size=14)),
            xaxis=dict(title=""),
            yaxis=dict(title="Year"),
        )
        st.plotly_chart(apply_clean_layout(fig_4a, height=400), use_container_width=True)

    # Chart 4B: Cumulative YTD Assembly Pace
    with t4_c2:
        cum_df = (
            df_prod_sales.groupby(["ANIO", "MES"], as_index=False)["PRODUCCION"]
            .sum()
            .sort_values(["ANIO", "MES"])
        )
        cum_df["CUM_PROD"] = cum_df.groupby("ANIO")["PRODUCCION"].cumsum()

        fig_4b = go.Figure()
        for yr in sorted(cum_df["ANIO"].unique()):
            sub_y = cum_df[cum_df["ANIO"] == yr]
            if yr == max_year:
                l_color, l_width, l_op = SE_GUINDA, 3.5, 1.0
            elif yr == prev_year:
                l_color, l_width, l_op = SE_VERDE, 2.5, 0.95
            else:
                l_color, l_width, l_op = SE_GRAY_MUTED, 1.2, 0.45

            fig_4b.add_trace(
                go.Scatter(
                    x=[MONTH_NAMES[m] for m in sub_y["MES"]],
                    y=sub_y["CUM_PROD"],
                    mode="lines",
                    name=str(yr),
                    opacity=l_op,
                    showlegend=(yr in {prev_year, max_year}),
                    line=dict(color=l_color, width=l_width),
                    hovertemplate=f"<b>{yr} (%{{x}})</b><br>Cumulative: %{{y:,.0f}}<extra></extra>",
                )
            )
        fig_4b.update_layout(
            title=dict(text=f"Cumulative YTD Assembly Pace ({max_year} vs. {prev_year})", font=dict(size=14)),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
            xaxis=dict(title=""),
            yaxis=dict(title="Cumulative Units", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_4b, height=400), use_container_width=True)


# ------------------------------------------------------------------------------
# TAB 5: TARIFF WATERFALL & POLICY LEVERS
# ------------------------------------------------------------------------------
with tab5:
    st.markdown(
        f"""
        <div class="insight-box">
            <b>Tariff Sensitivity & Industrial Policy Simulator:</b> Adjust external shock and absorption levers
            below to stress-test net Mexican light-vehicle assembly ({period_label} {max_year}).
        </div>
        """,
        unsafe_allow_html=True,
    )

    s1, s2, s3 = st.columns(3)
    with s1:
        tariff_shock_pct = st.slider(
            "U.S. Tariff Shock (% drop in U.S.-bound exports)",
            min_value=0,
            max_value=30,
            value=10,
            step=1,
        )
    with s2:
        diversification_pct = st.slider(
            "Non-U.S. Diversification (% expansion in other markets)",
            min_value=0,
            max_value=40,
            value=15,
            step=1,
        )
    with s3:
        domestic_stim_pct = st.slider(
            "Domestic Market Stimulus (% lift in local retail)",
            min_value=0,
            max_value=25,
            value=8,
            step=1,
        )

    dom_curr = df_prod_sales.loc[df_prod_sales["ANIO"] == max_year, "VENTAS"].sum()
    base_vol = prod_curr if prod_curr > 0 else 1.0

    impact_tariff = -usa_curr * (tariff_shock_pct / 100.0)
    impact_divers = non_usa_curr * (diversification_pct / 100.0)
    impact_dom = dom_curr * (domestic_stim_pct / 100.0)
    projected_vol = max(0.0, base_vol + impact_tariff + impact_divers + impact_dom)
    net_diff = projected_vol - base_vol
    net_pct = (net_diff / base_vol) * 100

    wf_c1, wf_c2 = st.columns([1.35, 1.0])

    # Chart 5A: Assembly Stress-Test Waterfall (Crimson, Teal, Gold)
    with wf_c1:
        fig_wf = go.Figure(
            go.Waterfall(
                orientation="v",
                measure=["absolute", "relative", "relative", "relative", "total"],
                x=[
                    f"{max_year} Baseline",
                    "U.S. Tariff Shock",
                    "Non-U.S. Diversification",
                    "Domestic Stimulus",
                    "Projected Assembly",
                ],
                y=[base_vol, impact_tariff, impact_divers, impact_dom, projected_vol],
                text=[
                    f"<b>{base_vol / 1e6:.2f}M</b>",
                    f"<b>{impact_tariff:+,.0f}</b>",
                    f"<b>{impact_divers:+,.0f}</b>",
                    f"<b>{impact_dom:+,.0f}</b>",
                    f"<b>{projected_vol / 1e6:.2f}M</b>",
                ],
                textposition="outside",
                connector=dict(line=dict(color=SE_GRAY_MUTED, width=1.5)),
                decreasing=dict(marker=dict(color=SE_GUINDA)),
                increasing=dict(marker=dict(color=SE_VERDE)),
                totals=dict(marker=dict(color=SE_DORADO)),
                hovertemplate="<b>%{x}</b><br>Volume / Delta: %{y:,.0f} units<extra></extra>",
            )
        )
        fig_wf.update_layout(
            title=dict(
                text=f"Assembly Stress-Test Waterfall ({net_diff:+,.0f} units | {net_pct:+.1f}%)",
                font=dict(size=14),
            ),
            showlegend=False,
            xaxis=dict(title=""),
            yaxis=dict(title="Units", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_wf, height=400), use_container_width=True)

    with wf_c2:
        st.markdown(
            f"""
            <div class="policy-card alert" style="margin-bottom: 0.75rem;">
                <div style="font-weight: 800; color: {SE_GUINDA}; font-size: 0.95rem;">
                    1. USMCA Rules-of-Origin Compliance Shield
                </div>
                <p style="font-size: 0.86rem; margin-top: 0.35rem; margin-bottom: 0;">
                    Prioritize 75% Regional Value Content (RVC) and steel/aluminum traceability audits for
                    automakers with &gt;80% U.S. export dependency to prevent MFN tariff exposure.
                </p>
            </div>
            <div class="policy-card" style="margin-bottom: 0.75rem;">
                <div style="font-weight: 800; color: {SE_VERDE}; font-size: 0.95rem;">
                    2. Non-U.S. Ro-Ro Port Corridor Acceleration
                </div>
                <p style="font-size: 0.86rem; margin-top: 0.35rem; margin-bottom: 0;">
                    Expand maritime Ro-Ro capacity at Veracruz, Lázaro Cárdenas, and Altamira toward Canada,
                    the EU, and Pacific Alliance markets to absorb up to {abs(impact_divers):,.0f} additional units.
                </p>
            </div>
            <div class="policy-card gold">
                <div style="font-weight: 800; color: {SE_DORADO}; font-size: 0.95rem;">
                    3. Domestic Fleet Renewal & Local Content Credit
                </div>
                <p style="font-size: 0.86rem; margin-top: 0.35rem; margin-bottom: 0;">
                    Deploy targeted financing for domestic light-vehicle fleet modernization tied to Mexican
                    Tier-1/Tier-2 supplier content (+{impact_dom:,.0f} projected domestic units).
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )