from pathlib import Path
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ==============================================================================
# 1. PAGE CONFIG & SECRETARÍA DE ECONOMÍA INSTITUTIONAL PALETTE
# ==============================================================================
st.set_page_config(
    page_title="Monitor Automotriz RAIAVL | Secretaría de Economía",
    page_icon="🇲🇽",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Institutional gob.mx/se Colorblind-Safe Palette + Big Book of Dashboards Highlight Gray
SE_GUINDA = "#8B1E3F"
SE_GUINDA_DARK = "#591026"
SE_VERDE = "#1B7A63"
SE_VERDE_DARK = "#104C3E"
SE_VERDE_LIGHT = "#E6F3F0"
SE_DORADO = "#B38A36"
SE_OXFORD = "#3B5978"
SE_SLATE = "#64748B"
SE_GRAY_MUTED = "#CBD5E1"      # Baseline non-focal bars (Chapter 1 & 2 Highlight Scheme)
SE_GRAY_SUBTLE = "#E2E8F0"     # Secondary stacked baseline bars
SE_BG = "#F6F7F9"
SE_CARD = "#FFFFFF"
SE_TEXT = "#161A1D"

MONTH_NAMES = {
    1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
    7: "Jul", 8: "Ago", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dic",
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
        return "Pick Ups"
    if "SUBCOMPACTO" in s:
        return "Subcompactos"
    if "COMPACTO" in s:
        return "Compactos"
    if "LUJO" in s or "DEPORTIVO" in s:
        return "De Lujo / Deportivos"
    return "Minivans / Otros"


@st.cache_data(show_spinner="Cargando base histórica RAIAVL (INEGI 2005–2026)...")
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
            "No se encontró `dataset_final_raiavl.csv` ni `dataset_final_raiavl.csv.gz` en la raíz del repositorio."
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
        st.error("No se pudieron interpretar las columnas ANIO y MES del archivo RAIAVL.")
        st.stop()

    df["ANIO"] = df["ANIO"].astype(int)
    df["MES"] = df["MES"].astype(int)

    for text_col, fallback in [
        ("MARCA", "SIN MARCA"),
        ("MODELO", "SIN MODELO"),
        ("SEGMENTO", "OTROS"),
        ("PAIS_DESTINO", "NO ESPECIFICADO"),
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

# ==============================================================================
# 4. SIDEBAR CONTROLS
# ==============================================================================
with st.sidebar:
    st.markdown("### Filtros Estratégicos RAIAVL")
    ytd_only = st.toggle(
        f"Comparabilidad Estacional (Ene–{MONTH_NAMES.get(max_month_latest, max_month_latest)})",
        value=True,
        help="Recorta todos los años al mismo corte mensual disponible del último año para evitar sesgos de cierre parcial.",
    )

    min_year = int(df_raw["ANIO"].min())
    default_start = max(min_year, 2010) if max_year > 2010 else min_year
    year_range = st.slider(
        "Ventana Histórica",
        min_value=min_year,
        max_value=max_year,
        value=(default_start, max_year),
    )

    all_brands = sorted(df_raw["MARCA"].unique().tolist())
    sel_brands = st.multiselect(
        "Armadora (Marca)",
        options=all_brands,
        default=[],
        placeholder="Todas las armadoras",
    )

    all_segments = ["SUVs", "Pick Ups", "Compactos", "Subcompactos", "De Lujo / Deportivos", "Minivans / Otros"]
    available_segments = [s for s in all_segments if s in df_raw["SEG_CLEAN"].unique()]
    sel_segments = st.multiselect(
        "Segmento Vehicular",
        options=available_segments,
        default=[],
        placeholder="Todos los segmentos",
    )

    all_dests = sorted(df_raw["PAIS_DESTINO"].unique().tolist())
    sel_dests = st.multiselect(
        "País Destino (Exportación)",
        options=all_dests,
        default=[],
        placeholder="Todos los destinos",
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
    st.warning("No hay registros disponibles con la combinación actual de filtros.")
    st.stop()

# Grain-exact aggregation tables:
# 1) Production & Domestic Sales grain: (ANIO, MES, MARCA, MODELO, SEG_CLEAN)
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
period_label = f"Ene–{MONTH_NAMES.get(max_month_latest, max_month_latest)}" if ytd_only else "Año Completo"

st.markdown(
    f"""
    <div class="hero-banner">
        <div class="hero-kicker">Secretaría de Economía · Inteligencia Industrial RAIAVL (INEGI)</div>
        <h1 class="hero-title">Monitor Estratégico de Manufactura, Exportación y Mercado Interno Automotriz</h1>
        <p class="hero-subtitle">
            Diagnóstico estructural 2005–{max_year} · Corte activo: <b>{period_label}</b> ·
            Jerarquía visual de alto contraste enfocada en el cierre {prev_year}–{max_year}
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
        return "Sin base previa"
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
            <div class="kpi-label">Ensamble {period_label} {max_year}</div>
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
            <div class="kpi-label">Exportación a EE.UU. ({max_year})</div>
            <div class="kpi-value">{usa_curr:,.0f}</div>
            <div class="kpi-delta delta-neu">{usa_share:.1f}% del total exportado</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k3:
    d_class_nu = "delta-pos" if non_usa_curr >= non_usa_prev else "delta-neg"
    st.markdown(
        f"""
        <div class="kpi-card verde">
            <div class="kpi-label">Exportación Resto del Mundo</div>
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
            <div class="kpi-label">Mezcla SUV en Ensamble</div>
            <div class="kpi-value">{suv_share:.1f}%</div>
            <div class="kpi-delta delta-neu">{suv_curr:,.0f} unidades SUV en {max_year}</div>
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
        margin=dict(l=12, r=margin_r, t=42, b=28),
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
# TAB 1: PRODUCTION & SEGMENT PIVOT (ALL BAR CHARTS USE HIGHLIGHT SCHEME)
# ------------------------------------------------------------------------------
with tab1:
    st.markdown(
        f"""
        <div class="insight-box">
            <b>Lectura Ejecutiva:</b> Tras superar las contracciones de 2009 y 2020, la plataforma manufacturera
            mexicana consolidó su pivote estructural hacia <b>SUVs y Pick Ups</b>. Las barras históricas se atenúan
            en gris neutro para centrar la lectura en el desempeño <b>{prev_year}–{max_year}</b>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_a, col_b = st.columns([1.15, 1.0])

    # Chart 1A: Annual Assembly Bar Chart (Highlight only prev_year & max_year)
    with col_a:
        ann_prod = (
            df_prod_sales.groupby("ANIO", as_index=False)["PRODUCCION"]
            .sum()
            .sort_values("ANIO")
        )
        focal_years = {prev_year, max_year}
        bar_colors = [
            SE_GUINDA if y in focal_years else SE_GRAY_MUTED for y in ann_prod["ANIO"]
        ]
        bar_labels = [
            f"<b>{v / 1e6:.2f}M</b>" if y in focal_years else ""
            for y, v in zip(ann_prod["ANIO"], ann_prod["PRODUCCION"])
        ]

        fig_1a = go.Figure(
            go.Bar(
                x=ann_prod["ANIO"].astype(str),
                y=ann_prod["PRODUCCION"],
                marker_color=bar_colors,
                text=bar_labels,
                textposition="outside",
                textfont=dict(size=11, color=SE_GUINDA_DARK),
                hovertemplate="<b>Año %{x}</b><br>Ensamble: %{y:,.0f} unidades<extra></extra>",
            )
        )
        for shock_yr, shock_txt in [(2009, "Crisis 2009"), (2020, "Choque COVID-19")]:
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
            title=dict(
                text=f"Ensamble Ligero Anual ({period_label}) — Foco en {prev_year}–{max_year}",
                font=dict(size=14),
            ),
            showlegend=False,
            xaxis=dict(title="", tickangle=-45),
            yaxis=dict(title="Unidades Ensambladas", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_1a, height=390), use_container_width=True)

    # Chart 1B: Segment Mix Stacked Bar (Highlight SUVs & Pick Ups; mute legacy cars in grays)
    with col_b:
        seg_yr = (
            df_prod_sales.groupby(["ANIO", "SEG_CLEAN"], as_index=False)["PRODUCCION"]
            .sum()
        )
        seg_totals = seg_yr.groupby("ANIO")["PRODUCCION"].transform("sum")
        seg_yr["SHARE"] = np.where(seg_totals > 0, seg_yr["PRODUCCION"] / seg_totals * 100, 0)

        seg_order = [
            "SUVs",
            "Pick Ups",
            "Compactos",
            "Subcompactos",
            "De Lujo / Deportivos",
            "Minivans / Otros",
        ]
        seg_palette = {
            "SUVs": SE_VERDE,
            "Pick Ups": SE_OXFORD,
            "Compactos": "#94A3B8",
            "Subcompactos": SE_GRAY_MUTED,
            "De Lujo / Deportivos": "#E2E8F0",
            "Minivans / Otros": "#F1F5F9",
        }

        fig_1b = go.Figure()
        for seg_name in seg_order:
            sub = seg_yr[seg_yr["SEG_CLEAN"] == seg_name].sort_values("ANIO")
            if sub.empty:
                continue
            labels_seg = [
                f"<b>{sh:.0f}%</b>" if (seg_name == "SUVs" and yr == max_year) else ""
                for yr, sh in zip(sub["ANIO"], sub["SHARE"])
            ]
            fig_1b.add_trace(
                go.Bar(
                    name=seg_name,
                    x=sub["ANIO"].astype(str),
                    y=sub["SHARE"],
                    marker_color=seg_palette[seg_name],
                    text=labels_seg,
                    textposition="inside",
                    textfont=dict(color="#FFFFFF", size=11),
                    hovertemplate=f"<b>{seg_name} (%{{x}})</b><br>Participación: %{{y:.1f}}%<extra></extra>",
                )
            )

        fig_1b.update_layout(
            barmode="stack",
            title=dict(
                text="Composición por Segmento (%) — Pivote hacia SUVs y Pick Ups",
                font=dict(size=14),
            ),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(size=10)),
            xaxis=dict(title="", tickangle=-45),
            yaxis=dict(title="Participación (%)", range=[0, 100], showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_1b, height=390), use_container_width=True)

    col_c, col_d = st.columns([1.0, 1.15])

    # Chart 1C: YoY Growth Bar Chart (Highlight shocks & latest year only)
    with col_c:
        ann_yoy = ann_prod.copy()
        ann_yoy["YOY"] = ann_yoy["PRODUCCION"].pct_change() * 100
        ann_yoy = ann_yoy.dropna(subset=["YOY"])

        yoy_colors = []
        yoy_labels = []
        for yr, val in zip(ann_yoy["ANIO"], ann_yoy["YOY"]):
            if yr == max_year:
                yoy_colors.append(SE_VERDE if val >= 0 else SE_GUINDA)
                yoy_labels.append(f"<b>{val:+.1f}%</b>")
            elif yr in {2009, 2020}:
                yoy_colors.append(SE_GUINDA)
                yoy_labels.append(f"<b>{val:+.1f}%</b>")
            else:
                yoy_colors.append(SE_GRAY_MUTED)
                yoy_labels.append("")

        fig_1c = go.Figure(
            go.Bar(
                x=ann_yoy["ANIO"].astype(str),
                y=ann_yoy["YOY"],
                marker_color=yoy_colors,
                text=yoy_labels,
                textposition="outside",
                textfont=dict(size=10),
                hovertemplate="<b>Año %{x}</b><br>Variación Anual: %{y:+.1f}%<extra></extra>",
            )
        )
        fig_1c.add_hline(y=0, line_width=1, line_color=SE_SLATE)
        fig_1c.update_layout(
            title=dict(text="Variación Anual del Ensamble (% YoY)", font=dict(size=14)),
            showlegend=False,
            xaxis=dict(title="", tickangle=-45),
            yaxis=dict(title="Cambio Anual (%)", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_1c, height=380), use_container_width=True)

    # Chart 1D: Top 10 Assembled Models (Sorted Horizontal Bar, Top 3 Highlighted)
    with col_d:
        latest_models = (
            df_prod_sales[df_prod_sales["ANIO"] == max_year]
            .groupby(["MARCA", "MODELO"], as_index=False)["PRODUCCION"]
            .sum()
            .sort_values("PRODUCCION", ascending=False)
            .head(10)
        )
        latest_models["ETIQUETA"] = latest_models["MARCA"] + " · " + latest_models["MODELO"]
        top3_set = set(latest_models["ETIQUETA"].head(3))

        m_colors = [
            SE_GUINDA if lbl in top3_set else SE_GRAY_MUTED
            for lbl in latest_models["ETIQUETA"]
        ]
        m_labels = [
            f"<b>{val:,.0f}</b>" if lbl in top3_set else ""
            for lbl, val in zip(latest_models["ETIQUETA"], latest_models["PRODUCCION"])
        ]

        fig_1d = go.Figure(
            go.Bar(
                x=latest_models["PRODUCCION"],
                y=latest_models["ETIQUETA"],
                orientation="h",
                marker_color=m_colors,
                text=m_labels,
                textposition="outside",
                textfont=dict(size=11, color=SE_GUINDA_DARK),
                hovertemplate="<b>%{y}</b><br>Ensamble: %{x:,.0f} unidades<extra></extra>",
            )
        )
        fig_1d.update_layout(
            title=dict(
                text=f"Top 10 Modelos Ensamblados ({period_label} {max_year}) — Líderes Top 3",
                font=dict(size=14),
            ),
            showlegend=False,
            yaxis=dict(autorange="reversed", title=""),
            xaxis=dict(title="Unidades Ensambladas", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_1d, height=380, margin_r=65), use_container_width=True)


# ------------------------------------------------------------------------------
# TAB 2: U.S. VS. GLOBAL TRADE
# ------------------------------------------------------------------------------
with tab2:
    st.markdown(
        f"""
        <div class="insight-box">
            <b>Exposición Comercial T-MEC:</b> Más de cuatro quintas partes de la exportación automotriz mexicana
            tienen como destino <b>Estados Unidos</b>. Diversificar hacia Canadá, Europa y América Latina amortigua
            riesgos arancelarios sin frenar la escala operativa.
        </div>
        """,
        unsafe_allow_html=True,
    )

    t2_c1, t2_c2 = st.columns([1.15, 1.0])

    # Chart 2A: Dual-series U.S. vs Non-U.S. Export Trend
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
                name="Estados Unidos",
                line=dict(color=SE_GUINDA, width=3),
                marker=dict(size=6),
                hovertemplate="<b>EE.UU. (%{x})</b><br>Exportación: %{y:,.0f}<extra></extra>",
            )
        )
        fig_2a.add_trace(
            go.Scatter(
                x=non_usa_df["ANIO"],
                y=non_usa_df["EXPORTACION"],
                mode="lines+markers",
                name="Resto del Mundo",
                line=dict(color=SE_VERDE, width=3),
                marker=dict(size=6),
                hovertemplate="<b>Resto del Mundo (%{x})</b><br>Exportación: %{y:,.0f}<extra></extra>",
            )
        )
        fig_2a.update_layout(
            title=dict(text=f"Trayectoria de Exportación: EE.UU. vs. Resto del Mundo ({period_label})", font=dict(size=14)),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
            xaxis=dict(title=""),
            yaxis=dict(title="Unidades Exportadas", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_2a, height=380), use_container_width=True)

    # Chart 2B: Top Secondary Non-U.S. Destinations (Horizontal Sorted Highlight Bar Chart)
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
                hovertemplate="<b>%{y}</b><br>Exportación: %{x:,.0f} unidades<extra></extra>",
            )
        )
        fig_2b.update_layout(
            title=dict(text=f"Principales Destinos fuera de EE.UU. ({max_year}) — Top 3 Mercados", font=dict(size=14)),
            showlegend=False,
            yaxis=dict(autorange="reversed", title=""),
            xaxis=dict(title="Unidades Exportadas", showgrid=True, gridcolor="#ECEFF3"),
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
                "Exportación Total: %{x:,.0f}<br>"
                "Dependencia EE.UU.: %{y:.1f}%<extra></extra>"
            ),
        )
    )
    fig_2c.add_hline(
        y=80,
        line_dash="dash",
        line_color=SE_GUINDA,
        annotation_text="Umbral Alta Exposición Arancelaria (80% EE.UU.)",
        annotation_position="bottom right",
    )
    fig_2c.update_layout(
        title=dict(text=f"Matriz de Exposición Arancelaria por Armadora ({max_year})", font=dict(size=14)),
        xaxis=dict(title="Volumen Total Exportado (Unidades)", showgrid=True, gridcolor="#ECEFF3"),
        yaxis=dict(title="Participación EE.UU. (%)", range=[0, 108], showgrid=True, gridcolor="#ECEFF3"),
    )
    st.plotly_chart(apply_clean_layout(fig_2c, height=390), use_container_width=True)


# ------------------------------------------------------------------------------
# TAB 3: DOMESTIC SPLIT & PEER BENCHMARK
# ------------------------------------------------------------------------------
with tab3:
    st.markdown(
        f"""
        <div class="insight-box">
            <b>Balance Mercado Interno vs. Plataforma Exportadora:</b> Mientras armadoras de volumen exportador
            destinan más del 85% de su producción al exterior, marcas con fuerte red de distribución local sostienen
            el abasto doméstico en México.
        </div>
        """,
        unsafe_allow_html=True,
    )

    t3_c1, t3_c2 = st.columns([1.15, 1.0])

    # Chart 3A: Domestic Retail vs Export Allocation by Top Automakers (Highlight Top 3 OEMs)
    with t3_c1:
        ps_oem = (
            df_prod_sales[df_prod_sales["ANIO"] == max_year]
            .groupby("MARCA", as_index=False)
            .agg(PRODUCCION=("PRODUCCION", "sum"), VENTAS=("VENTAS", "sum"))
        )
        ex_oem = (
            df_exp[df_exp["ANIO"] == max_year]
            .groupby("MARCA", as_index=False)["EXPORTACION"]
            .sum()
        )
        oem_split = pd.merge(ps_oem, ex_oem, on="MARCA", how="outer").fillna(0)
        oem_split["TOTAL_ACT"] = oem_split["EXPORTACION"] + oem_split["VENTAS"]
        oem_split = oem_split.sort_values("TOTAL_ACT", ascending=False).head(10)

        top3_oems = set(oem_split["MARCA"].head(3))
        exp_colors = [SE_GUINDA if m in top3_oems else SE_GRAY_MUTED for m in oem_split["MARCA"]]
        dom_colors = [SE_OXFORD if m in top3_oems else SE_GRAY_SUBTLE for m in oem_split["MARCA"]]
        exp_labels = [
            f"<b>{v:,.0f}</b>" if m in top3_oems else ""
            for m, v in zip(oem_split["MARCA"], oem_split["EXPORTACION"])
        ]

        fig_3a = go.Figure()
        fig_3a.add_trace(
            go.Bar(
                name="Exportación (Top 3 en Guinda)",
                y=oem_split["MARCA"],
                x=oem_split["EXPORTACION"],
                orientation="h",
                marker_color=exp_colors,
                text=exp_labels,
                textposition="inside",
                textfont=dict(color="#FFFFFF", size=10),
                hovertemplate="<b>%{y}</b><br>Exportación: %{x:,.0f}<extra></extra>",
            )
        )
        fig_3a.add_trace(
            go.Bar(
                name="Ventas Internas (Top 3 en Azul Oxford)",
                y=oem_split["MARCA"],
                x=oem_split["VENTAS"],
                orientation="h",
                marker_color=dom_colors,
                hovertemplate="<b>%{y}</b><br>Ventas Internas: %{x:,.0f}<extra></extra>",
            )
        )
        fig_3a.update_layout(
            barmode="stack",
            title=dict(text=f"Asignación Exportación vs. Mercado Interno ({max_year}) — Top 10 Armadoras", font=dict(size=14)),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=10)),
            yaxis=dict(autorange="reversed", title=""),
            xaxis=dict(title="Unidades", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_3a, height=390), use_container_width=True)

    # Chart 3B: Automaker Production Ranking Bump Chart (Highlight Top 3)
    with t3_c2:
        recent_years = sorted(df_prod_sales["ANIO"].unique())[-6:]
        rank_df = (
            df_prod_sales[df_prod_sales["ANIO"].isin(recent_years)]
            .groupby(["ANIO", "MARCA"], as_index=False)["PRODUCCION"]
            .sum()
        )
        rank_df = rank_df[rank_df["PRODUCCION"] > 0].copy()
        rank_df["RANK"] = rank_df.groupby("ANIO")["PRODUCCION"].rank(ascending=False, method="min")
        top_curr_brands = (
            rank_df[rank_df["ANIO"] == max_year]
            .sort_values("RANK")
            .head(8)["MARCA"]
            .tolist()
        )
        rank_plot = rank_df[rank_df["MARCA"].isin(top_curr_brands)]

        bump_highlight = {}
        if len(top_curr_brands) >= 1:
            bump_highlight[top_curr_brands[0]] = SE_GUINDA
        if len(top_curr_brands) >= 2:
            bump_highlight[top_curr_brands[1]] = SE_VERDE
        if len(top_curr_brands) >= 3:
            bump_highlight[top_curr_brands[2]] = SE_OXFORD

        fig_3b = go.Figure()
        for brand in reversed(top_curr_brands):
            sub_b = rank_plot[rank_plot["MARCA"] == brand].sort_values("ANIO")
            is_hi = brand in bump_highlight
            fig_3b.add_trace(
                go.Scatter(
                    x=sub_b["ANIO"].astype(str),
                    y=sub_b["RANK"],
                    mode="lines+markers",
                    name=brand,
                    line=dict(
                        color=bump_highlight.get(brand, SE_GRAY_MUTED),
                        width=3 if is_hi else 1.5,
                    ),
                    marker=dict(size=8 if is_hi else 5),
                    hovertemplate=f"<b>{brand} (%{{x}})</b><br>Posición Nacional: #%{{y:.0f}}<extra></extra>",
                )
            )
        fig_3b.update_layout(
            title=dict(text="Evolución de Ranking de Ensamble (Últimos 6 Años)", font=dict(size=14)),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=10)),
            xaxis=dict(title=""),
            yaxis=dict(title="Posición (#1 = Líder)", autorange="reversed", dtick=1, showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_3b, height=390), use_container_width=True)

    # Chart 3C: Head-to-Head Assembly vs Retail Sales Scatter
    oem_scatter = ps_oem[(ps_oem["PRODUCCION"] > 0) | (ps_oem["VENTAS"] > 0)].copy()
    oem_scatter["IS_TOP"] = oem_scatter["MARCA"].isin(top3_oems)
    q75_ventas = oem_scatter["VENTAS"].quantile(0.75) if not oem_scatter.empty else 0
    fig_3c = go.Figure(
        go.Scatter(
            x=oem_scatter["PRODUCCION"],
            y=oem_scatter["VENTAS"],
            mode="markers+text",
            text=np.where(oem_scatter["IS_TOP"] | (oem_scatter["VENTAS"] > q75_ventas), oem_scatter["MARCA"], ""),
            textposition="top center",
            marker=dict(
                size=11,
                color=np.where(oem_scatter["IS_TOP"], SE_GUINDA, SE_SLATE),
                opacity=0.85,
            ),
            hovertemplate="<b>%{text}</b><br>Ensamble: %{x:,.0f}<br>Ventas Internas: %{y:,.0f}<extra></extra>",
        )
    )
    fig_3c.update_layout(
        title=dict(text=f"Comparativo Operativo: Ensamble Nacional vs. Ventas al Público ({max_year})", font=dict(size=14)),
        xaxis=dict(title="Unidades Ensambladas en México", showgrid=True, gridcolor="#ECEFF3"),
        yaxis=dict(title="Ventas al Público en México", showgrid=True, gridcolor="#ECEFF3"),
    )
    st.plotly_chart(apply_clean_layout(fig_3c, height=360), use_container_width=True)


# ------------------------------------------------------------------------------
# TAB 4: SEASONALITY & SHOCK MATRIX
# ------------------------------------------------------------------------------
with tab4:
    st.markdown(
        f"""
        <div class="insight-box">
            <b>Ritmo Mensual y Continuidad Operativa:</b> Los paros técnicos de verano (julio) y cierre de año
            (diciembre) marcan la estacionalidad natural de planta. La curva acumulada permite monitorear si
            <b>{max_year}</b> mantiene ritmo récord frente a <b>{prev_year}</b>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    t4_c1, t4_c2 = st.columns([1.15, 1.0])

    # Chart 4A: Monthly Seasonality Heatmap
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
                colorbar=dict(title="Unidades"),
                hovertemplate="<b>%{y} · %{x}</b><br>Ensamble: %{z:,.0f}<extra></extra>",
            )
        )
        fig_4a.update_layout(
            title=dict(text="Mapa de Calor de Estacionalidad Mensual de Ensamble", font=dict(size=14)),
            xaxis=dict(title=""),
            yaxis=dict(title="Año"),
        )
        st.plotly_chart(apply_clean_layout(fig_4a, height=400), use_container_width=True)

    # Chart 4B: Cumulative YTD Pace Line Chart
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
                    hovertemplate=f"<b>Año {yr} (%{{x}})</b><br>Acumulado: %{{y:,.0f}}<extra></extra>",
                )
            )
        fig_4b.update_layout(
            title=dict(text=f"Ritmo Acumulado Mensual ({max_year} vs. {prev_year} e Histórico)", font=dict(size=14)),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
            xaxis=dict(title=""),
            yaxis=dict(title="Unidades Acumuladas", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_4b, height=400), use_container_width=True)


# ------------------------------------------------------------------------------
# TAB 5: TARIFF WATERFALL & POLICY LEVERS (ACT PAGE)
# ------------------------------------------------------------------------------
with tab5:
    st.markdown(
        f"""
        <div class="insight-box">
            <b>Simulador de Sensibilidad Arancelaria y Política Industrial:</b> Ajuste los parámetros de choque
            externo y palancas de absorción para estimar el impacto neto sobre el volumen de ensamble
            ({period_label} {max_year}).
        </div>
        """,
        unsafe_allow_html=True,
    )

    s1, s2, s3 = st.columns(3)
    with s1:
        tariff_shock_pct = st.slider(
            "Choque Arancelario EE.UU. (% caída en envíos a EE.UU.)",
            min_value=0,
            max_value=30,
            value=10,
            step=1,
        )
    with s2:
        diversification_pct = st.slider(
            "Diversificación No-EE.UU. (% expansión otros destinos)",
            min_value=0,
            max_value=40,
            value=15,
            step=1,
        )
    with s3:
        domestic_stim_pct = st.slider(
            "Estímulo Mercado Interno / Contenido Regional (%)",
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

    with wf_c1:
        fig_wf = go.Figure(
            go.Waterfall(
                orientation="v",
                measure=["absolute", "relative", "relative", "relative", "total"],
                x=[
                    f"Base {max_year}",
                    "Choque Arancelario EE.UU.",
                    "Diversificación Global",
                    "Estímulo Interno",
                    "Ensamble Proyectado",
                ],
                y=[base_vol, impact_tariff, impact_divers, impact_dom, projected_vol],
                text=[
                    f"{base_vol / 1e6:.2f}M",
                    f"{impact_tariff:+,.0f}",
                    f"{impact_divers:+,.0f}",
                    f"{impact_dom:+,.0f}",
                    f"{projected_vol / 1e6:.2f}M",
                ],
                textposition="outside",
                connector=dict(line=dict(color=SE_GRAY_MUTED, width=1.5)),
                decreasing=dict(marker=dict(color=SE_GUINDA)),
                increasing=dict(marker=dict(color=SE_VERDE)),
                totals=dict(marker=dict(color=SE_OXFORD)),
                hovertemplate="<b>%{x}</b><br>Impacto / Volumen: %{y:,.0f} unidades<extra></extra>",
            )
        )
        fig_wf.update_layout(
            title=dict(
                text=f"Cascada de Impacto Neto en Ensamble ({net_diff:+,.0f} uds | {net_pct:+.1f}%)",
                font=dict(size=14),
            ),
            showlegend=False,
            xaxis=dict(title=""),
            yaxis=dict(title="Unidades", showgrid=True, gridcolor="#ECEFF3"),
        )
        st.plotly_chart(apply_clean_layout(fig_wf, height=400), use_container_width=True)

    with wf_c2:
        st.markdown(
            f"""
            <div class="policy-card alert" style="margin-bottom: 0.75rem;">
                <div style="font-weight: 800; color: {SE_GUINDA}; font-size: 0.95rem;">
                    1. Blindaje de Reglas de Origen T-MEC
                </div>
                <p style="font-size: 0.86rem; margin-top: 0.35rem; margin-bottom: 0;">
                    Priorizar auditorías de Valor de Contenido Regional (75% VCR) y acero/aluminio en armadoras
                    con exposición mayor al 80% hacia EE.UU. para evitar aranceles NMF.
                </p>
            </div>
            <div class="policy-card" style="margin-bottom: 0.75rem;">
                <div style="font-weight: 800; color: {SE_VERDE}; font-size: 0.95rem;">
                    2. Aceleración Logística hacia Mercados No-EE.UU.
                </div>
                <p style="font-size: 0.86rem; margin-top: 0.35rem; margin-bottom: 0;">
                    Habilitar corredores portuarios Ro-Ro (Veracruz, Lázaro Cárdenas, Altamira) hacia Canadá,
                    Unión Europea y Alianza del Pacífico para absorber hasta {abs(impact_divers):,.0f} unidades adicionales.
                </p>
            </div>
            <div class="policy-card">
                <div style="font-weight: 800; color: {SE_OXFORD}; font-size: 0.95rem;">
                    3. Renovación Vehicular y Financiamiento Interno
                </div>
                <p style="font-size: 0.86rem; margin-top: 0.35rem; margin-bottom: 0;">
                    Impulsar esquemas de renovación de flota ligera con proveeduría nacional para fortalecer
                    la absorción doméstica (+{impact_dom:,.0f} unidades proyectadas).
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )