import pandas as pd


def apply_filters(
    df: pd.DataFrame,
    start_date=None,
    end_date=None,
    country=None
) -> pd.DataFrame:
    """Apply inclusive date and optional country filters."""

    filtered = df.copy()

    if start_date is not None:
        start_date = pd.Timestamp(start_date)
        filtered = filtered[
            filtered["InvoiceDate"] >= start_date
        ]

    if end_date is not None:
        end_date = pd.Timestamp(end_date) + pd.Timedelta(days=1)
        filtered = filtered[
            filtered["InvoiceDate"] < end_date
        ]

    if country is not None and country != "All countries":
        filtered = filtered[
            filtered["Country"] == country
        ]

    return filtered