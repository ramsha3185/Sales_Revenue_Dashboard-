
import streamlit as st
import pandas as pd

from dashboard.filters import apply_filters
from dashboard.metrics import calculate_kpis
from dashboard.charts import (
    create_monthly_chart,
    create_top_products_chart,
    create_country_chart,
)
from dashboard.duplicates import get_duplicate_summary


def apply_dashboard_style():
    """Apply the dashboard visual theme."""

    st.markdown("""
    <style>

    /* Main background */
    .stApp {
        background-color: #F4F6F8;
    }

    /* Sidebar background */
    [data-testid="stSidebar"] {
        background-color: #14243A;
        color: #FFFFFF;
    }

    /* Sidebar headings and labels */
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] .stMarkdown {
        color: #FFFFFF;
    }

    /* Sidebar date input */
    [data-testid="stSidebar"] [data-testid="stDateInput"] input,
    [data-testid="stSidebar"] [data-testid="stDateInput"] input:focus,
    [data-testid="stSidebar"] [data-testid="stDateInput"] input:hover,
    [data-testid="stSidebar"] [data-baseweb="input"] input {
        background-color: #FFFFFF !important;
        color: #14243A !important;
        -webkit-text-fill-color: #14243A !important;
        border: 1px solid #D9A441 !important;
        border-radius: 8px !important;
        caret-color: #14243A !important;
    }

    /* Date input container */
    [data-testid="stSidebar"] [data-testid="stDateInput"] {
        background-color: transparent;
    }

    /* Date input calendar icon */
    [data-testid="stSidebar"] [data-testid="stDateInput"] svg {
        color: #14243A !important;
        fill: #14243A !important;
    }

    /* Date input label */
    [data-testid="stSidebar"] [data-testid="stDateInput"] label {
        color: #FFFFFF !important;
        font-weight: 600;
    }

    /* Country dropdown */
    [data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div {
        background-color: #FFFFFF;
        border-radius: 8px;
    }

    [data-testid="stSidebar"] [data-testid="stSelectbox"] input {
        color: #14243A !important;
        -webkit-text-fill-color: #14243A !important;
    }

    [data-testid="stSidebar"] [data-testid="stSelectbox"] svg {
        color: #14243A !important;
        fill: #14243A !important;
    }

    /* Main headings */
    h1, h2, h3 {
        color: #14243A;
        font-weight: 700;
    }

    /* Dashboard header */
    .dashboard-header {
        background: #14243A;
        padding: 25px 30px;
        border-radius: 14px;
        margin-bottom: 25px;
    }

    .dashboard-header h1 {
        color: #FFFFFF;
        margin: 0;
        font-size: 30px;
    }

    .dashboard-header p {
        color: #D9E2EC;
        margin: 7px 0 0 0;
        font-size: 14px;
    }

    /* KPI cards */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E3E8EF;
        border-radius: 12px;
        padding: 18px;
        min-height: 112px;
        box-shadow: 0 2px 8px rgba(20, 36, 58, 0.04);
    }

    .kpi-label {
        color: #64748B;
        font-size: 13px;
        font-weight: 600;
        margin-bottom: 10px;
    }

    .kpi-value {
        color: #14243A;
        font-size: 25px;
        font-weight: 700;
    }

    /* Section descriptions */
    .section-note {
        color: #64748B;
        font-size: 13px;
        margin-top: -10px;
        margin-bottom: 15px;
    }

    /* Tabs */
    div[data-testid="stTabs"] button {
        font-weight: 600;
    }

    /* Charts */
    div[data-testid="stPlotlyChart"] {
        background: #FFFFFF;
        border-radius: 12px;
        padding: 8px;
        border: 1px solid #E3E8EF;
    }

    /* Tables */
    div[data-testid="stDataFrame"] {
        border: 1px solid #E3E8EF;
        border-radius: 10px;
    }

    /* Buttons */
    div.stButton > button {
        background-color: #168C83;
        color: #FFFFFF;
        border: none;
        border-radius: 8px;
        font-weight: 600;
    }

    div.stButton > button:hover {
        background-color: #11736C;
        color: #FFFFFF;
    }

    </style>
    """, unsafe_allow_html=True)


def render_kpi_card(label, value):
    """Render one dashboard KPI card."""

    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_dashboard(df: pd.DataFrame):
    """Render the Sales and Revenue Dashboard."""

    apply_dashboard_style()

    # Dashboard header
    st.markdown("""
    <div class="dashboard-header">
        <h1>Sales & Revenue Dashboard</h1>
        <p>Online Retail | Business Intelligence & Performance Analytics</p>
    </div>
    """, unsafe_allow_html=True)

    # Sidebar filters
    st.sidebar.title("Dashboard Controls")
    st.sidebar.caption("Customize your reporting view")

    min_date = df["InvoiceDate"].min().date()
    max_date = df["InvoiceDate"].max().date()

    countries = sorted(
        df["Country"].dropna().unique().tolist()
    )

    # Reset filters
    if st.sidebar.button(
        "Reset All Filters",
        use_container_width=True,
    ):
        st.session_state["date_range_filter"] = (
            min_date,
            max_date,
        )
        st.session_state["country_filter"] = "All countries"
        st.rerun()

    # Date filter
    selected_dates = st.sidebar.date_input(
        "Reporting Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="date_range_filter",
    )

    # Country filter
    selected_country = st.sidebar.selectbox(
        "Country",
        ["All countries"] + countries,
        key="country_filter",
    )

    if isinstance(selected_dates, (tuple, list)):
        if len(selected_dates) == 2:
            start_date, end_date = selected_dates
        elif len(selected_dates) == 1:
            start_date = selected_dates[0]
            end_date = selected_dates[0]
        else:
            start_date = min_date
            end_date = max_date
    else:
        start_date = selected_dates
        end_date = selected_dates

    # Apply filters
    filtered_df = apply_filters(
        df,
        start_date=start_date,
        end_date=end_date,
        country=selected_country,
    )

    st.caption(
        f"Reporting period: {start_date} to {end_date} | "
        f"Country: {selected_country} | "
        f"Records: {len(filtered_df):,}"
    )

    if filtered_df.empty:
        st.warning(
            "No transactions found for the selected filters."
        )
        return

    # KPI section
    st.subheader("Business Performance")

    st.markdown(
        '<p class="section-note">Key performance indicators for the selected reporting period.</p>',
        unsafe_allow_html=True,
    )

    kpis = calculate_kpis(filtered_df)

    row_one = st.columns(4)

    with row_one[0]:
        render_kpi_card(
            "Gross Sales",
            f"£{kpis['gross_sales']:,.2f}",
        )

    with row_one[1]:
        render_kpi_card(
            "Reversal Value",
            f"£{kpis['reversal_value']:,.2f}",
        )

    with row_one[2]:
        render_kpi_card(
            "Net Sales",
            f"£{kpis['net_sales']:,.2f}",
        )

    with row_one[3]:
        render_kpi_card(
            "Total Orders",
            f"{kpis['total_orders']:,}",
        )

    st.write("")

    row_two = st.columns(3)

    with row_two[0]:
        render_kpi_card(
            "Units Sold",
            f"{kpis['units_sold']:,}",
        )

    with row_two[1]:
        render_kpi_card(
            "Units Reversed",
            f"{kpis['units_reversed']:,}",
        )

    with row_two[2]:
        aov = kpis["average_order_value"]

        aov_display = (
            f"£{aov:,.2f}"
            if aov is not None
            else "Not available"
        )

        render_kpi_card(
            "Average Order Value",
            aov_display,
        )

    st.write("")

    # Dashboard tabs
    overview_tab, transactions_tab, quality_tab = st.tabs([
        "Performance Overview",
        "Transaction Details",
        "Data Quality",
    ])

    # Performance Overview
    with overview_tab:

        st.subheader("Sales Trends")

        st.plotly_chart(
            create_monthly_chart(filtered_df),
            use_container_width=True,
        )

        left_chart, right_chart = st.columns(2)

        with left_chart:
            st.subheader("Top 10 Products")

            st.plotly_chart(
                create_top_products_chart(filtered_df),
                use_container_width=True,
            )

        with right_chart:
            st.subheader("Country Performance")

            st.plotly_chart(
                create_country_chart(filtered_df),
                use_container_width=True,
            )

        # Cancellation and reversal details
        st.subheader("Cancellation and Reversal Details")

        reversals = filtered_df[
            filtered_df["Classification"]
            == "Product cancellation/reversal"
        ]

        st.metric(
            "Product Reversal Records",
            f"{len(reversals):,}",
        )

        if not reversals.empty:
            st.dataframe(
                reversals,
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No product reversals found.")

        st.caption(
            "Cancellation and reversal records do not confirm that goods were returned."
        )

        # Non-product summary
        st.subheader("Non-Product Charges and Reversals")

        non_product = filtered_df[
            filtered_df["Classification"].isin([
                "Charge/other non-product",
                "Non-product reversal",
            ])
        ].copy()

        if not non_product.empty:

            non_product["Amount"] = (
                non_product["Quantity"].abs()
                * non_product["UnitPrice"]
            )

            non_product_summary = (
                non_product.groupby(
                    ["StockCode", "Classification"],
                    as_index=False,
                )
                .agg(
                    Row_Count=("StockCode", "size"),
                    Value=("Amount", "sum"),
                )
            )

            st.dataframe(
                non_product_summary,
                use_container_width=True,
                hide_index=True,
            )

        else:
            st.info(
                "No non-product charges or reversals found."
            )

    # Transaction Details
    with transactions_tab:

        st.subheader("Transaction Records")

        st.caption(
            f"{len(filtered_df):,} records match the selected filters."
        )

        page_size = 1000

        total_pages = max(
            1,
            (len(filtered_df) - 1) // page_size + 1
        )

        page_number = st.number_input(
            "Page number",
            min_value=1,
            max_value=total_pages,
            value=1,
            step=1,
            key="transaction_page",
        )

        start_index = (page_number - 1) * page_size
        end_index = start_index + page_size

        st.dataframe(
            filtered_df.iloc[start_index:end_index],
            use_container_width=True,
            hide_index=True,
        )

        st.caption(
            f"Page {page_number} of {total_pages} | "
            f"Showing records {start_index + 1} to "
            f"{min(end_index, len(filtered_df))}"
        )

    # Data Quality
    with quality_tab:

        st.subheader("Classification Summary")

        classification_summary = (
            df["Classification"]
            .value_counts()
            .rename_axis("Classification")
            .reset_index(name="Row Count")
        )

        st.dataframe(
            classification_summary,
            use_container_width=True,
            hide_index=True,
        )

        st.subheader("Duplicate Record Analysis")

        duplicate_summary = get_duplicate_summary(df)

        # Duplicate counts
        duplicate_columns = st.columns(3)

        duplicate_columns[0].metric(
            "Duplicate Groups",
            f"{duplicate_summary['duplicate_groups']:,}",
        )

        duplicate_columns[1].metric(
            "Flagged Duplicate Rows",
            f"{duplicate_summary['flagged_rows']:,}",
        )

        duplicate_columns[2].metric(
            "Additional Copies",
            f"{duplicate_summary['additional_copies']:,}",
        )

        # Financial impact of additional copies
        st.markdown("**Financial Impact of Additional Copies**")

        impact_columns = st.columns(3)

        impact_columns[0].metric(
            "Gross Sales Impact",
            f"£{duplicate_summary['gross_sales_impact']:,.2f}",
        )

        impact_columns[1].metric(
            "Reversal Impact",
            f"£{duplicate_summary['reversal_impact']:,.2f}",
        )

        impact_columns[2].metric(
            "Net Sales Impact",
            f"£{duplicate_summary['net_sales_impact']:,.2f}",
        )

        st.info(
            "Duplicate records are retained and flagged. "
            "They are not automatically deleted."
        )
