
from pathlib import Path

import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_ROOT / "data" / "Online Retail.xlsx"
WORKSHEET_NAME = "Online Retail"


@st.cache_data
def load_data() -> pd.DataFrame:
    """Load the original Online Retail dataset."""

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found at: {DATA_FILE}"
        )

    return pd.read_excel(
        DATA_FILE,
        sheet_name=WORKSHEET_NAME,
        engine="openpyxl"
    )
