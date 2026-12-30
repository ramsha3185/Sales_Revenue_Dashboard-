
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
    """Return duplicate groups, flagged rows and additional copies."""

    duplicate_mask = df.duplicated(
        subset=SOURCE_COLUMNS,
        keep=False
    )

    additional_copies = df.duplicated(
        subset=SOURCE_COLUMNS,
        keep="first"
    )

    return {
        "duplicate_groups": int(
            df.loc[duplicate_mask, SOURCE_COLUMNS]
            .drop_duplicates()
            .shape[0]
        ),
        "flagged_rows": int(duplicate_mask.sum()),
        "additional_copies": int(additional_copies.sum()),
    }
