
import pandas as pd
import plotly.express as px


def create_monthly_chart(df: pd.DataFrame):
    """Show monthly gross sales and product reversals."""

    sales = df[
        df["Classification"] == "Valid product sale"
    ].copy()

    reversals = df[
        df["Classification"] == "Product cancellation/reversal"
    ].copy()

    sales["Month"] = (
        sales["InvoiceDate"].dt.to_period("M").astype(str)
    )

    reversals["Month"] = (
        reversals["InvoiceDate"].dt.to_period("M").astype(str)
    )

    monthly_sales = (
        sales.assign(
            Value=sales["Quantity"] * sales["UnitPrice"],
            Type="Gross Sales"
        )
        .groupby(["Month", "Type"], as_index=False)["Value"]
        .sum()
    )

    monthly_reversals = (
        reversals.assign(
            Value=reversals["Quantity"].abs() * reversals["UnitPrice"],
            Type="Reversal Value"
        )
        .groupby(["Month", "Type"], as_index=False)["Value"]
        .sum()
    )

    monthly = pd.concat(
        [monthly_sales, monthly_reversals],
        ignore_index=True
    )

    fig = px.bar(
        monthly,
        x="Month",
        y="Value",
        color="Type",
        barmode="group",
        title="Monthly Gross Sales and Reversals",
        labels={
            "Month": "Month",
            "Value": "Amount (£)",
            "Type": "Transaction Type"
        }
    )

    return fig


def get_product_descriptions(df: pd.DataFrame) -> dict:
    """Select a consistent description for each product code."""

    descriptions = df[
        ["StockCode", "Description", "InvoiceDate"]
    ].copy()

    descriptions["Description"] = (
        descriptions["Description"]
        .astype("string")
        .str.strip()
    )

    descriptions = descriptions.dropna(
        subset=["StockCode", "Description"]
    )

    descriptions = descriptions[
        descriptions["Description"] != ""
    ]

    if descriptions.empty:
        return {}

    description_summary = (
        descriptions
        .groupby(
            ["StockCode", "Description"],
            as_index=False
        )
        .agg(
            Frequency=("Description", "size"),
            LatestDate=("InvoiceDate", "max")
        )
    )

    description_summary = description_summary.sort_values(
        ["Frequency", "LatestDate", "Description"],
        ascending=[False, False, True]
    )

    selected = description_summary.drop_duplicates(
        subset=["StockCode"],
        keep="first"
    )

    return dict(
        zip(
            selected["StockCode"],
            selected["Description"]
        )
    )


def create_top_products_chart(df: pd.DataFrame):
    """Show top 10 products with readable grouped bars."""

    sales = df[
        df["Classification"] == "Valid product sale"
    ].copy()

    reversals = df[
        df["Classification"] == "Product cancellation/reversal"
    ].copy()

    sales["GrossSales"] = (
        sales["Quantity"] * sales["UnitPrice"]
    )

    reversals["ReversalValue"] = (
        reversals["Quantity"].abs() * reversals["UnitPrice"]
    )

    gross = sales.groupby("StockCode")["GrossSales"].sum()

    reversal = reversals.groupby("StockCode")["ReversalValue"].sum()

    products = pd.DataFrame({
        "Gross Sales": gross,
        "Reversal Value": reversal
    }).fillna(0)

    products["Net Sales"] = (
        products["Gross Sales"] - products["Reversal Value"]
    )

    top_products = (
        products.sort_values(
            "Gross Sales",
            ascending=False
        )
        .head(10)
        .reset_index()
    )

    if top_products.empty:
        return px.bar(title="No product sales available")

    description_map = get_product_descriptions(df)

    top_products["Description"] = (
        top_products["StockCode"]
        .map(description_map)
        .fillna("Unknown Product")
    )

    top_products["Product"] = (
        top_products["StockCode"]
        + " - "
        + top_products["Description"]
    )

    chart_data = top_products.melt(
        id_vars=["StockCode", "Description", "Product"],
        value_vars=[
            "Gross Sales",
            "Reversal Value",
            "Net Sales"
        ],
        var_name="Sales Type",
        value_name="Amount"
    )

    product_order = (
        top_products
        .sort_values("Gross Sales", ascending=True)["Product"]
        .tolist()
    )

    fig = px.bar(
        chart_data,
        x="Amount",
        y="Product",
        color="Sales Type",
        orientation="h",
        barmode="group",
        custom_data=[
            "StockCode",
            "Description",
            "Sales Type"
        ],
        color_discrete_map={
            "Gross Sales": "#2878B5",
            "Reversal Value": "#F28E2B",
            "Net Sales": "#20A486"
        },
        title="Top 10 Products by Gross Sales",
        labels={
            "Amount": "Amount (GBP £)",
            "Product": "Product (Code and Description)"
        }
    )

    fig.update_traces(
        hovertemplate=(
            "<b>Product Code:</b> %{customdata[0]}<br>"
            "<b>Description:</b> %{customdata[1]}<br>"
            "<b>Sales Type:</b> %{customdata[2]}<br>"
            "<b>Amount:</b> £%{x:,.2f}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        autosize=True,
        height=760,
        hovermode="closest",
        bargap=0.28,
        bargroupgap=0.12,
        margin=dict(
            l=40,
            r=30,
            t=135,
            b=100
        ),
        title=dict(
            text="Top 10 Products by Gross Sales",
            x=0.0,
            y=0.98,
            xanchor="left",
            yanchor="top"
        ),
        legend=dict(
            title_text="",
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
            font=dict(size=12)
        ),
        yaxis=dict(
            title="Product (Code and Description)",
            categoryorder="array",
            categoryarray=product_order,
            autorange="reversed",
            automargin=True,
            title_standoff=20,
            tickfont=dict(size=11)
        ),
        xaxis=dict(
            title="Amount (GBP £)",
            title_standoff=16,
            tickformat=",.0f",
            tickangle=-35,
            automargin=True,
            showgrid=True
        )
    )

    return fig


def create_country_chart(df: pd.DataFrame):
    """Show gross sales by country."""

    sales = df[
        df["Classification"] == "Valid product sale"
    ].copy()

    sales["GrossSales"] = (
        sales["Quantity"] * sales["UnitPrice"]
    )

    country_sales = (
        sales.groupby("Country", as_index=False)["GrossSales"]
        .sum()
        .sort_values("GrossSales", ascending=False)
    )

    fig = px.bar(
        country_sales,
        x="Country",
        y="GrossSales",
        title="Gross Sales by Country",
        labels={
            "Country": "Country",
            "GrossSales": "Gross Sales (£)"
        }
    )

    return fig
