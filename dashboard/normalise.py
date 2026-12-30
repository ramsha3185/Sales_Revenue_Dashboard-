
import pandas as pd


def normalise_data(df: pd.DataFrame) -> pd.DataFrame:
    """Standardise text fields without deleting source records."""

    normalised = df.copy()

    # Preserve identifiers as text
    normalised["InvoiceNo"] = normalised["InvoiceNo"].astype("string")
    normalised["StockCode"] = normalised["StockCode"].astype("string")

    # Remove surrounding spaces
    for column in ["InvoiceNo", "StockCode", "Description", "Country"]:
        normalised[column] = normalised[column].str.strip()

    # Standardise StockCode matching
    normalised["StockCode"] = normalised["StockCode"].str.upper()

    # Preserve missing descriptions and customer IDs
    normalised["Description"] = normalised["Description"].replace("", pd.NA)

    return normalised
