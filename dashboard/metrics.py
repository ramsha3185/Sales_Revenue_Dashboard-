import pandas as pd


def calculate_kpis(df: pd.DataFrame) -> dict:
    """Calculate dashboard KPIs using SRS definitions."""

    sales = df[
        df["Classification"] == "Valid product sale"
    ]

    reversals = df[
        df["Classification"] == "Product cancellation/reversal"
    ]

    gross_sales = (
        sales["Quantity"] * sales["UnitPrice"]
    ).sum()

    reversal_value = (
        reversals["Quantity"].abs()
        * reversals["UnitPrice"]
    ).sum()

    net_sales = gross_sales - reversal_value

    total_orders = sales["InvoiceNo"].nunique()

    units_sold = sales["Quantity"].sum()

    units_reversed = reversals["Quantity"].abs().sum()

    average_order_value = (
        gross_sales / total_orders
        if total_orders > 0
        else None
    )

    return {
        "gross_sales": round(float(gross_sales), 2),
        "reversal_value": round(float(reversal_value), 2),
        "net_sales": round(float(net_sales), 2),
        "total_orders": int(total_orders),
        "units_sold": int(units_sold),
        "units_reversed": int(units_reversed),
        "average_order_value": (
            round(float(average_order_value), 2)
            if average_order_value is not None
            else None
        ),
    }