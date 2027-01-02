
import pandas as pd


SOURCE_COLUMNS = [
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
]


def flag_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Flag every row in an exact duplicate group without deleting rows."""

    result = df.copy()

    duplicate_mask = result.duplicated(
        subset=SOURCE_COLUMNS,
        keep=False
    )

    result["IsDuplicate"] = duplicate_mask

    return result


def get_duplicate_summary(df: pd.DataFrame) -> dict:
    """Return duplicate counts and financial impact of additional copies."""

    duplicate_mask = df.duplicated(
        subset=SOURCE_COLUMNS,
        keep=False
    )

    additional_copies_mask = df.duplicated(
        subset=SOURCE_COLUMNS,
        keep="first"
    )

    additional_copies = df.loc[additional_copies_mask].copy()

    duplicate_groups = (
        df.loc[duplicate_mask, SOURCE_COLUMNS]
        .drop_duplicates()
        .shape[0]
    )

    valid_sales = (
        additional_copies["Classification"]
        == "Valid product sale"
    )

    product_reversals = (
        additional_copies["Classification"]
        == "Product cancellation/reversal"
    )

    gross_sales_impact = (
        additional_copies.loc[valid_sales, "Quantity"]
        * additional_copies.loc[valid_sales, "UnitPrice"]
    ).sum()

    reversal_impact = (
        additional_copies.loc[product_reversals, "Quantity"].abs()
        * additional_copies.loc[product_reversals, "UnitPrice"]
    ).sum()

    net_sales_impact = gross_sales_impact - reversal_impact

    return {
        "duplicate_groups": int(duplicate_groups),
        "flagged_rows": int(duplicate_mask.sum()),
        "additional_copies": int(additional_copies_mask.sum()),
        "gross_sales_impact": round(float(gross_sales_impact), 2),
        "reversal_impact": round(float(reversal_impact), 2),
        "net_sales_impact": round(float(net_sales_impact), 2),
    }
