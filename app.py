
import streamlit as st

from dashboard.loader import load_data
from dashboard.validation import validate_dataframe
from dashboard.normalise import normalise_data
from dashboard.classify import classify_rows
from dashboard.duplicates import flag_duplicates
from dashboard.ui import render_dashboard


st.set_page_config(
    page_title="Sales & Revenue Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def prepare_dashboard_data():
    """Load, validate and prepare the retail dataset."""

    raw_df = load_data()

    validate_dataframe(raw_df)

    normalised_df = normalise_data(raw_df)

    classified_df = classify_rows(normalised_df)

    prepared_df = flag_duplicates(classified_df)

    return prepared_df


def main():
    st.set_option("client.showErrorDetails", False)

    try:
        df = prepare_dashboard_data()
        render_dashboard(df)

    except FileNotFoundError:
        st.error(
            "Dataset file not found. Please check the data folder."
        )

    except (ValueError, TypeError) as error:
        st.error(f"Data validation failed: {error}")

    except Exception:
        st.error(
            "An unexpected error occurred while loading the dashboard."
        )


if __name__ == "__main__":
    main()
