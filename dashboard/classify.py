
import pandas as pd


PRODUCT_CODE_PATTERN = (
    r"^(?:\d{5}[A-Z]*|DCGS\d{4}[A-Z]?|DCGSSBOY|DCGSSGIRL|PADS)$"
)

NON_PRODUCT_CODES = {
    "POST",
    "DOT",
    "C2",
    "M",
    "D",
    "S",
    "AMAZONFEE",
    "BANK CHARGES",
    "CRUK",
    "B",
}

GIFT_CODE_PATTERN = r"^GIFT_0001_\d+$"


def classify_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Assign exactly one SRS-defined classification to each row."""

    result = df.copy()

    invoice = result["InvoiceNo"].astype("string").str.strip()
    stock = result["StockCode"].astype("string").str.strip().str.upper()

    quantity = pd.to_numeric(result["Quantity"], errors="coerce")
    unit_price = pd.to_numeric(result["UnitPrice"], errors="coerce")

    is_c_invoice = invoice.str.upper().str.startswith("C", na=False)
    is_a_invoice = invoice.str.upper().str.startswith("A", na=False)

    valid_invoice = invoice.str.fullmatch(
        r"(?:[0-9]+|[CA][0-9]+)", case=False, na=False
    )

    is_product = stock.str.fullmatch(
        PRODUCT_CODE_PATTERN, na=False
    )

    is_non_product = (
        stock.isin(NON_PRODUCT_CODES)
        | stock.str.fullmatch(GIFT_CODE_PATTERN, na=False)
    )

    flagged = (
        invoice.isna()
        | stock.isna()
        | quantity.isna()
        | unit_price.isna()
        | ~valid_invoice
        | ~(is_product | is_non_product)
        | ((quantity == 0) & ~is_c_invoice & ~is_a_invoice)
        | (
            is_c_invoice
            & ~((quantity < 0) & (unit_price > 0))
        )
    )

    valid_row = ~flagged

    conditions = [
        flagged,
        valid_row & is_a_invoice,
        valid_row & is_c_invoice & is_product,
        valid_row & is_c_invoice & is_non_product,
        valid_row & ~is_c_invoice & ~is_a_invoice & (quantity < 0),
        valid_row & ~is_c_invoice & ~is_a_invoice
        & (quantity > 0) & (unit_price <= 0),
        valid_row & ~is_c_invoice & ~is_a_invoice
        & is_non_product & (quantity > 0) & (unit_price > 0),
        valid_row & ~is_c_invoice & ~is_a_invoice
        & is_product & (quantity > 0) & (unit_price > 0),
    ]

    categories = [
        "Flagged for review",
        "Accounting adjustment",
        "Product cancellation/reversal",
        "Non-product reversal",
        "Stock/non-sale adjustment",
        "Zero-price non-sale",
        "Charge/other non-product",
        "Valid product sale",
    ]

    result["Classification"] = pd.Series(
        pd.NA, index=result.index, dtype="string"
    )

    for condition, category in zip(conditions, categories):
        result.loc[condition, "Classification"] = category

    if result["Classification"].isna().any():
        raise ValueError("Some rows could not be classified.")

    return result
