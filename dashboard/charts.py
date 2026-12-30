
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


def create_top_products_chart(df: pd.DataFrame):
    """Show top 10 products by gross sales with reversal and net values."""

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

    gross = (
        sales.groupby("StockCode")["GrossSales"]
        .sum()
    )

    reversal = (
        reversals.groupby("StockCode")["ReversalValue"]
        .sum()
    )

    products = pd.DataFrame({
        "Gross Sales": gross,
        "Reversal Value": reversal
    }).fillna(0)

    products["Net Sales"] = (
        products["Gross Sales"] - products["Reversal Value"]
    )

    top_products = (
        products.sort_values(
            "Gross Sales", ascending=False
        )
        .head(10)
        .reset_index()
    )

    chart_data = top_products.melt(
        id_vars="StockCode",
        value_vars=[
            "Gross Sales",
            "Reversal Value",
            "Net Sales"
        ],
        var_name="Sales Type",
        value_name="Amount"
    )

    fig = px.bar(
        chart_data,
        x="Amount",
        y="StockCode",
        color="Sales Type",
        orientation="h",
        barmode="group",
        title="Top 10 Products: Gross, Reversal and Net Sales",
        labels={
            "Amount": "Amount (£)",
            "StockCode": "Product Code",
            "Sales Type": "Sales Type"
        }
    )

    fig.update_layout(
        yaxis={"categoryorder": "total ascending"}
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
