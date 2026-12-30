
import pandas as pd


REQUIRED_COLUMNS = [
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
]


def validate_columns(df: pd.DataFrame) -> None:
    """Check that all required dataset columns are present."""

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )


def validate_dataframe(df: pd.DataFrame) -> None:
    """Validate the basic structure of the dataset."""

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame.")

    validate_columns(df)

    if df.empty:
        raise ValueError("The dataset is empty.")

