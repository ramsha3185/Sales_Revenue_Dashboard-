
import pandas as pd
import pytest

from dashboard.loader import load_data
from dashboard.validation import validate_columns, validate_dataframe
from dashboard.normalise import normalise_data
from dashboard.classify import classify_rows
from dashboard.filters import apply_filters
from dashboard.metrics import calculate_kpis
from dashboard.duplicates import flag_duplicates, get_duplicate_summary
from dashboard.charts import (
    create_monthly_chart,
    create_top_products_chart,
    create_country_chart,
)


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


def sample_data():
    """Create a small dataset for testing."""

    return pd.DataFrame([
        ["10001", "85123A", "Product A", 2, "2021-01-01", 5.0, 100, "UK"],
        ["C10002", "85123A", "Product A", -1, "2021-01-02", 4.0, 100, "UK"],
        ["10003", "POST", "Postage", 1, "2021-01-03", 3.0, 100, "UK"],
        ["C10004", "POST", "Postage", -1, "2021-01-04", 3.0, 100, "UK"],
        ["10005", "85123A", "Product A", -2, "2021-01-05", 5.0, 100, "UK"],
        ["10006", "85123A", "Product A", 1, "2021-01-06", 0.0, 100, "UK"],
        ["A10007", "85123A", "Product A", 1, "2021-01-07", 5.0, 100, "UK"],
        ["X10008", "85123A", "Product A", 1, "2021-01-08", 5.0, 100, "UK"],
    ], columns=SOURCE_COLUMNS).assign(
        InvoiceDate=lambda df: pd.to_datetime(df["InvoiceDate"])
    )


def test_required_columns():
    df = sample_data()
    validate_columns(df)


def test_missing_column_is_rejected():
    df = sample_data().drop(columns=["Country"])

    with pytest.raises(ValueError):
        validate_columns(df)


def test_empty_dataframe_is_rejected():
    df = pd.DataFrame(columns=SOURCE_COLUMNS)

    with pytest.raises(ValueError):
        validate_dataframe(df)


def test_normalisation():
    df = sample_data()
    df.loc[0, "StockCode"] = " 85123a "
    df.loc[0, "Country"] = " UK "

    result = normalise_data(df)

    assert result.loc[0, "StockCode"] == "85123A"
    assert result.loc[0, "Country"] == "UK"
    assert len(result) == len(df)


def test_classification():
    result = classify_rows(normalise_data(sample_data()))

    expected = [
        "Valid product sale",
        "Product cancellation/reversal",
        "Charge/other non-product",
        "Non-product reversal",
        "Stock/non-sale adjustment",
        "Zero-price non-sale",
        "Accounting adjustment",
        "Flagged for review",
    ]

    assert result["Classification"].tolist() == expected
    assert result["Classification"].notna().all()


def test_date_and_country_filters():
    df = classify_rows(normalise_data(sample_data()))

    result = apply_filters(
        df,
        start_date="2021-01-02",
        end_date="2021-01-05",
        country="UK",
    )

    assert len(result) == 4
    assert result["InvoiceDate"].min() >= pd.Timestamp("2021-01-02")
    assert result["InvoiceDate"].max() < pd.Timestamp("2021-01-06")


def test_kpi_calculations():
    df = classify_rows(normalise_data(sample_data()))

    result = calculate_kpis(df)

    assert result["gross_sales"] == 10.00
    assert result["reversal_value"] == 4.00
    assert result["net_sales"] == 6.00
    assert result["total_orders"] == 1
    assert result["units_sold"] == 2
    assert result["units_reversed"] == 1
    assert result["average_order_value"] == 10.00


def test_empty_kpi_average_order_value():
    df = classify_rows(normalise_data(sample_data()))

    df = df[df["Classification"] != "Valid product sale"]

    result = calculate_kpis(df)

    assert result["total_orders"] == 0
    assert result["average_order_value"] is None


def test_duplicate_analysis():
    df = pd.DataFrame([
        ["10001", "85123A", "Product A", 2, pd.Timestamp("2021-01-01"), 5.0, 100, "UK", "Valid product sale"],
        ["10001", "85123A", "Product A", 2, pd.Timestamp("2021-01-01"), 5.0, 100, "UK", "Valid product sale"],
        ["C10002", "85123A", "Product A", -1, pd.Timestamp("2021-01-02"), 4.0, 100, "UK", "Product cancellation/reversal"],
        ["C10002", "85123A", "Product A", -1, pd.Timestamp("2021-01-02"), 4.0, 100, "UK", "Product cancellation/reversal"],
    ], columns=SOURCE_COLUMNS + ["Classification"])

    flagged = flag_duplicates(df)
    summary = get_duplicate_summary(df)

    assert len(flagged) == 4
    assert flagged["IsDuplicate"].sum() == 4

    assert summary["duplicate_groups"] == 2
    assert summary["flagged_rows"] == 4
    assert summary["additional_copies"] == 2
    assert summary["gross_sales_impact"] == 10.00
    assert summary["reversal_impact"] == 4.00
    assert summary["net_sales_impact"] == 6.00


def test_full_dataset_acceptance_values():
    raw = load_data()

    assert raw.shape == (541909, 8)

    validate_dataframe(raw)

    df = classify_rows(normalise_data(raw))

    expected_counts = {
        "Valid product sale": 527761,
        "Product cancellation/reversal": 8704,
        "Charge/other non-product": 2342,
        "Stock/non-sale adjustment": 1336,
        "Zero-price non-sale": 1179,
        "Non-product reversal": 584,
        "Accounting adjustment": 3,
        "Flagged for review": 0,
    }

    actual_counts = (
        df["Classification"]
        .value_counts()
        .reindex(expected_counts.keys(), fill_value=0)
        .to_dict()
    )

    assert actual_counts == expected_counts

    kpis = calculate_kpis(df)

    assert kpis["gross_sales"] == 10271433.06
    assert kpis["reversal_value"] == 478724.18
    assert kpis["net_sales"] == 9792708.88
    assert kpis["total_orders"] == 19773
    assert kpis["units_sold"] == 5577103
    assert kpis["units_reversed"] == 272030
    assert kpis["average_order_value"] == 519.47

    duplicate_summary = get_duplicate_summary(df)

    assert duplicate_summary["duplicate_groups"] == 4879
    assert duplicate_summary["flagged_rows"] == 10147
    assert duplicate_summary["additional_copies"] == 5268
    assert duplicate_summary["gross_sales_impact"] == 24213.74
    assert duplicate_summary["reversal_impact"] == 2823.02
    assert duplicate_summary["net_sales_impact"] == 21390.72


def test_monthly_chart():
    df = classify_rows(normalise_data(sample_data()))

    fig = create_monthly_chart(df)

    assert fig.layout.title.text == "Monthly Gross Sales and Reversals"
    assert len(fig.data) == 2

    chart_values = {
        trace.name: sum(trace.y)
        for trace in fig.data
    }

    assert chart_values["Gross Sales"] == 10.00
    assert chart_values["Reversal Value"] == 4.00


def test_top_products_chart():
    records = []

    for number in range(1, 12):
        records.append([
            str(20000 + number),
            f"{number:05d}",
            f"Product {number}",
            1,
            pd.Timestamp("2021-01-01"),
            float(number),
            100,
            "UK",
            "Valid product sale",
        ])

    df = pd.DataFrame(
        records,
        columns=SOURCE_COLUMNS + ["Classification"]
    )

    fig = create_top_products_chart(df)

    assert fig.layout.title.text == "Top 10 Products by Gross Sales"
    assert len(fig.data) == 3

    products = set()

    for trace in fig.data:
        products.update(trace.y)

    assert len(products) == 10


def test_country_chart():
    df = classify_rows(normalise_data(sample_data()))

    fig = create_country_chart(df)

    assert fig.layout.title.text == "Gross Sales by Country"
    assert len(fig.data) == 1

    assert list(fig.data[0].x) == ["UK"]
    assert list(fig.data[0].y) == [10.00]
