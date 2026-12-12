import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from src.queries import (
    get_filter_options,
    get_kpis,
    get_monthly_revenue,
    get_top_products,
    get_peak_hours,
)
from src.rfm import compute_rfm
from src.basket import compute_market_basket

# --------------------------------------------------
# Page Config & Custom CSS
# --------------------------------------------------
st.set_page_config(
    page_title="Retail Intelligence | Executive Analytics",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    /* Clean up default Streamlit chrome & spacing */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }

    /* Typography */
    h1 {
        font-size: 1.85rem !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em;
        color: #0F172A;
        margin-bottom: 0.25rem !important;
    }
    .subtitle {
        color: #64748B;
        font-size: 0.95rem;
        margin-bottom: 1.5rem;
    }
    .section-title {
        font-size: 1.05rem;
        font-weight: 600;
        color: #0F172A;
        margin-bottom: 0.25rem;
    }
    .section-caption {
        font-size: 0.82rem;
        color: #64748B;
        margin-bottom: 1rem;
    }

    /* Styled KPI Metric Cards */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 18px 20px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }
    div[data-testid="stMetric"] label {
        color: #64748B !important;
        font-size: 0.8rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    div[data-testid="stMetricValue"] {
        color: #0F172A !important;
        font-size: 1.65rem !important;
        font-weight: 700 !important;
    }

    /* Clean Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        border-bottom: 1px solid #E2E8F0;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 4px;
        font-weight: 500;
        color: #64748B;
    }
    .stTabs [aria-selected="true"] {
        color: #0F172A !important;
        font-weight: 600 !important;
    }
</style>
""", unsafe_allow_html=True)

# Unified Corporate Color Palette
PRIMARY = "#2563EB"      # Corporate Blue
SLATE_DARK = "#0F172A"
SLATE_MUTED = "#64748B"
GRID_COLOR = "#F1F5F9"
SEGMENT_COLORS = {
    "Champions": "#1D4ED8",
    "Loyal Customers": "#3B82F6",
    "New / Promising": "#0EA5E9",
    "Need Attention": "#94A3B8",
    "At Risk": "#F59E0B",
    "Hibernating": "#CBD5E1",
}

def style_chart(fig, height=360):
    """Apply clean, publication-grade Plotly layout styling."""
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, -apple-system, sans-serif", color=SLATE_DARK, size=12),
        xaxis=dict(showgrid=False, linecolor="#E2E8F0", tickfont=dict(color=SLATE_MUTED)),
        yaxis=dict(gridcolor=GRID_COLOR, zeroline=False, tickfont=dict(color=SLATE_MUTED)),
        hoverlabel=dict(bgcolor="#0F172A", font_size=12, font_color="#FFFFFF"),
        showlegend=False,
    )
    return fig

CHART_CONFIG = {"displayModeBar": False}

# --------------------------------------------------
# Cached Data Loaders
# --------------------------------------------------
@st.cache_data
def load_filters():
    return get_filter_options()

@st.cache_data
def load_overview(start_date, end_date, countries):
    return (
        get_kpis(start_date, end_date, countries),
        get_monthly_revenue(start_date, end_date, countries),
        get_top_products(start_date, end_date, countries),
        get_peak_hours(start_date, end_date, countries),
    )

@st.cache_data
def load_rfm():
    return compute_rfm()

@st.cache_data
def load_basket(min_support, min_lift):
    return compute_market_basket(min_support=min_support, min_lift=min_lift)

# --------------------------------------------------
# Sidebar Controls
# --------------------------------------------------
min_date_str, max_date_str, all_countries = load_filters()
min_date = pd.to_datetime(min_date_str).date()
max_date = pd.to_datetime(max_date_str).date()

with st.sidebar:
    st.markdown("### Filters")
    st.caption("Applies to Executive Overview metrics and charts.")

    date_range = st.date_input(
        "Transaction Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date, end_date = min_date, max_date

    selected_countries = st.multiselect(
        "Country / Region",
        options=all_countries,
        default=[],
        placeholder="All Countries",
    )

    st.divider()
    st.markdown("### Data Pipeline")
    st.caption(
        "Source: UCI Online Retail (SQLite)\n\n"
        "RFM and Market Basket models run across the full historical dataset for statistical stability."
    )

# Load Data
kpis_df, monthly_df, top_products_df, peak_df = load_overview(
    start_date, end_date, tuple(selected_countries)
)
rfm_df = load_rfm()

# --------------------------------------------------
# Header
# --------------------------------------------------
st.title("Retail Performance & Customer Intelligence")
region_label = ", ".join(selected_countries) if selected_countries else "All Regions"
st.markdown(
    f'<div class="subtitle">{start_date.strftime("%b %d, %Y")} — {end_date.strftime("%b %d, %Y")} &nbsp;|&nbsp; Scope: {region_label}</div>',
    unsafe_allow_html=True,
)

tab1, tab2, tab3 = st.tabs([
    "Executive Overview",
    "Customer Segmentation (RFM)",
    "Market Basket Analysis",
])

# ==================================================
# TAB 1: EXECUTIVE OVERVIEW
# ==================================================
with tab1:
    kpi = kpis_df.iloc[0]

    # Calculate MoM Revenue Delta if at least 2 months exist
    mom_delta = None
    if len(monthly_df) >= 2:
        last_rev = monthly_df.iloc[-1]["revenue"]
        prev_rev = monthly_df.iloc[-2]["revenue"]
        if prev_rev > 0:
            pct = ((last_rev - prev_rev) / prev_rev) * 100
            mom_delta = f"{pct:+.1f}% vs prior mo"

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Gross Revenue", f"£{kpi['total_revenue']:,.0f}", delta=mom_delta)
    c2.metric("Completed Orders", f"{int(kpi['total_orders']):,}")
    c3.metric("Active Customers", f"{int(kpi['unique_customers']):,}")
    c4.metric("Average Order Value", f"£{kpi['avg_order_value']:,.2f}")

    st.markdown("<br>", unsafe_allow_html=True)

    # Row 2: Revenue Trend + Top Products
    col_left, col_right = st.columns([3, 2], gap="large")

    with col_left:
        with st.container(border=True):
            st.markdown('<div class="section-title">Monthly Revenue Trend</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-caption">Net transaction value aggregated by calendar month</div>', unsafe_allow_html=True)

            fig_rev = go.Figure()
            fig_rev.add_trace(go.Scatter(
                x=monthly_df["month"],
                y=monthly_df["revenue"],
                mode="lines+markers",
                line=dict(color=PRIMARY, width=2.5),
                marker=dict(size=6, color=PRIMARY),
                fill="tozeroy",
                fillcolor="rgba(37, 99, 235, 0.08)",
                hovertemplate="<b>%{x}</b><br>Revenue: £%{y:,.2f}<extra></extra>",
            ))
            fig_rev.update_yaxes(tickprefix="£")
            st.plotly_chart(style_chart(fig_rev, height=340), use_container_width=True, config=CHART_CONFIG)

    with col_right:
        with st.container(border=True):
            st.markdown('<div class="section-title">Top 10 Products by Revenue</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-caption">Highest-grossing SKUs within selected period</div>', unsafe_allow_html=True)

            top_sorted = top_products_df.sort_values("revenue", ascending=True)
            top_sorted["short_name"] = top_sorted["product"].str.slice(0, 28)

            fig_prod = px.bar(
                top_sorted,
                x="revenue",
                y="short_name",
                orientation="h",
                hover_data={"product": True, "units_sold": True, "short_name": False},
            )
            fig_prod.update_traces(
                marker_color=PRIMARY,
                hovertemplate="<b>%{customdata[0]}</b><br>Revenue: £%{x:,.2f}<br>Units Sold: %{customdata[1]:,}<extra></extra>",
            )
            fig_prod.update_xaxes(tickprefix="£", title=None)
            fig_prod.update_yaxes(title=None)
            st.plotly_chart(style_chart(fig_prod, height=340), use_container_width=True, config=CHART_CONFIG)

    # Row 3: Peak-Hour Heatmap
    with st.container(border=True):
        st.markdown('<div class="section-title">Order Volume Heatmap (Day of Week vs. Hour)</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Identifies operational peak windows for staffing, promotions, and email sends</div>', unsafe_allow_html=True)

        day_order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        heatmap_data = (
            peak_df.pivot(index="day_name", columns="hour_of_day", values="order_count")
            .reindex(day_order)
            .fillna(0)
        )
        fig_heat = px.imshow(
            heatmap_data,
            color_continuous_scale=["#F8FAFC", "#BFDBFE", "#3B82F6", "#1E3A8A"],
            aspect="auto",
        )
        fig_heat.update_traces(
            hovertemplate="Day: <b>%{y}</b><br>Hour: <b>%{x}:00</b><br>Orders: <b>%{z:,.0f}</b><extra></extra>"
        )
        fig_heat.update_layout(
            height=300,
            margin=dict(l=10, r=10, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis_title="Hour of Day (24h)",
            yaxis_title=None,
            coloraxis_colorbar=dict(title="Orders", thickness=12),
        )
        st.plotly_chart(fig_heat, use_container_width=True, config=CHART_CONFIG)

# ==================================================
# TAB 2: CUSTOMER SEGMENTATION (RFM)
# ==================================================
with tab2:
    seg_summary = (
        rfm_df.groupby("Segment")
        .agg(
            Customers=("CustomerID", "count"),
            Total_Revenue=("Monetary", "sum"),
            Avg_Spend=("Monetary", "mean"),
            Avg_Recency=("Recency", "mean"),
            Avg_Frequency=("Frequency", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values("Total_Revenue", ascending=False)
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:
        with st.container(border=True):
            st.markdown('<div class="section-title">Customer Distribution by Segment</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-caption">Headcount segmented via Recency and Frequency quintiles</div>', unsafe_allow_html=True)

            fig_seg = px.bar(
                seg_summary.sort_values("Customers", ascending=True),
                x="Customers",
                y="Segment",
                orientation="h",
                color="Segment",
                color_discrete_map=SEGMENT_COLORS,
            )
            fig_seg.update_traces(hovertemplate="<b>%{y}</b><br>Customers: %{x:,}<extra></extra>")
            fig_seg.update_xaxes(title=None)
            fig_seg.update_yaxes(title=None)
            st.plotly_chart(style_chart(fig_seg, height=320), use_container_width=True, config=CHART_CONFIG)

    with col2:
        with st.container(border=True):
            st.markdown('<div class="section-title">Average Lifetime Value (£) by Segment</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-caption">Mean cumulative spend per customer in each cohort</div>', unsafe_allow_html=True)

            fig_ltv = px.bar(
                seg_summary.sort_values("Avg_Spend", ascending=True),
                x="Avg_Spend",
                y="Segment",
                orientation="h",
                color="Segment",
                color_discrete_map=SEGMENT_COLORS,
            )
            fig_ltv.update_traces(hovertemplate="<b>%{y}</b><br>Avg Spend: £%{x:,.2f}<extra></extra>")
            fig_ltv.update_xaxes(tickprefix="£", title=None)
            fig_ltv.update_yaxes(title=None)
            st.plotly_chart(style_chart(fig_ltv, height=320), use_container_width=True, config=CHART_CONFIG)

    with st.container(border=True):
        h_left, h_right = st.columns([3, 1])
        with h_left:
            st.markdown('<div class="section-title">Customer Cohort Directory</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-caption">Filter target segments for retention or VIP campaigns</div>', unsafe_allow_html=True)

        selected_segments = st.multiselect(
            "Filter Segments",
            options=seg_summary["Segment"].tolist(),
            default=["Champions", "At Risk"],
            label_visibility="collapsed",
        )
        filtered_rfm = rfm_df[rfm_df["Segment"].isin(selected_segments)].sort_values("Monetary", ascending=False)

        with h_right:
            csv_data = filtered_rfm.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="Export CSV",
                data=csv_data,
                file_name="rfm_customer_segments.csv",
                mime="text/csv",
                use_container_width=True,
            )

        st.dataframe(
            filtered_rfm[["CustomerID", "Segment", "Recency", "Frequency", "Monetary", "R_Score", "F_Score", "M_Score"]],
            use_container_width=True,
            hide_index=True,
            column_config={
                "CustomerID": st.column_config.NumberColumn("Customer ID", format="%d"),
                "Recency": st.column_config.NumberColumn("Recency (Days)", format="%d d"),
                "Frequency": st.column_config.NumberColumn("Orders", format="%d"),
                "Monetary": st.column_config.NumberColumn("Lifetime Spend", format="£%.2f"),
                "R_Score": st.column_config.ProgressColumn("R", min_value=1, max_value=5, format="%d"),
                "F_Score": st.column_config.ProgressColumn("F", min_value=1, max_value=5, format="%d"),
                "M_Score": st.column_config.ProgressColumn("M", min_value=1, max_value=5, format="%d"),
            },
        )

# ==================================================
# TAB 3: MARKET BASKET ANALYSIS
# ==================================================
with tab3:
    with st.container(border=True):
        st.markdown('<div class="section-title">Association Rule Thresholds</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Tune FP-Growth parameters to isolate high-confidence cross-sell bundles</div>', unsafe_allow_html=True)

        s1, s2 = st.columns(2, gap="large")
        min_sup = s1.slider("Minimum Support (Share of Total Orders)", 0.010, 0.050, 0.015, step=0.005)
        min_lift = s2.slider("Minimum Lift (Association Strength)", 1.0, 5.0, 1.5, step=0.5)

    rules_df = load_basket(min_sup, min_lift)

    if rules_df.empty:
        st.info("No product associations meet the current thresholds. Lower Minimum Support or Lift to view rules.")
    else:
        with st.container(border=True):
            st.markdown('<div class="section-title">Rule Strength Matrix (Support vs. Confidence)</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-caption">Marker size and color intensity represent Lift; top-right rules are strongest</div>', unsafe_allow_html=True)

            fig_basket = px.scatter(
                rules_df,
                x="support",
                y="confidence",
                size="lift",
                color="lift",
                color_continuous_scale=["#93C5FD", "#2563EB", "#1E3A8A"],
                hover_data={"antecedents": True, "consequents": True, "lift": ":.2f"},
            )
            fig_basket.update_traces(
                hovertemplate="<b>%{customdata[0]}</b> → <b>%{customdata[1]}</b><br>Support: %{x:.2%}<br>Confidence: %{y:.1%}<br>Lift: %{customdata[2]:.2f}x<extra></extra>"
            )
            fig_basket.update_xaxes(tickformat=".1%", title="Support")
            fig_basket.update_yaxes(tickformat=".0%", title="Confidence")
            st.plotly_chart(style_chart(fig_basket, height=360), use_container_width=True, config=CHART_CONFIG)

        with st.container(border=True):
            st.markdown('<div class="section-title">Recommended Product Bundles</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-caption">Ranked by Lift (likelihood of co-purchase relative to random chance)</div>', unsafe_allow_html=True)

            display_rules = rules_df.copy()
            display_rules["support_pct"] = display_rules["support"] * 100
            display_rules["confidence_pct"] = display_rules["confidence"] * 100

            st.dataframe(
                display_rules[["antecedents", "consequents", "support_pct", "confidence_pct", "lift"]],
                use_container_width=True,
                hide_index=True,
                column_config={
                    "antecedents": st.column_config.TextColumn("Base Product"),
                    "consequents": st.column_config.TextColumn("Recommended Add-On"),
                    "support_pct": st.column_config.NumberColumn("Support", format="%.2f%%"),
                    "confidence_pct": st.column_config.ProgressColumn("Confidence", min_value=0, max_value=100, format="%.1f%%"),
                    "lift": st.column_config.NumberColumn("Lift", format="%.2fx"),
                },
            )