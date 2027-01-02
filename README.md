# Sales and Revenue Dashboard

An interactive Sales and Revenue Dashboard built with Python, Streamlit, Pandas and Plotly.

## Project Overview

This project analyses historical online retail transactions and presents key sales performance indicators through an interactive dashboard.

It helps business owners and sales managers review sales performance, product trends, country-wise sales, cancellations and reversals.

The project uses the UCI Online Retail dataset. The dataset contains 541,909 transactions from 1 December 2010 to 9 December 2011.

## Live Dashboard

https://ramsha-sales-revenue-dashboard.streamlit.app/

## Features

- Seven key performance indicators
- Monthly Gross Sales and Reversal Value analysis
- Top 10 products by Gross Sales
- Country-wise Gross Sales analysis
- Date and country filters
- Transaction details with pagination
- Transaction classification
- Duplicate record detection and financial impact
- Non-product charges and reversals summary
- Data quality reporting

## Key Performance Indicators

- Gross Sales
- Cancellation/Reversal Value
- Net Sales
- Total Orders
- Units Sold
- Units Reversed
- Average Order Value

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Dashboard interface |
| Pandas | Data processing and analysis |
| openpyxl | Excel file loading |
| Plotly | Interactive visualisations |
| pytest | Automated testing |
| Git and GitHub | Version control and source code hosting |
| Streamlit Community Cloud | Application deployment |

## Dataset

**Source:** UCI Machine Learning Repository

**Dataset:** Online Retail

**Creator:** Chen, D. (2015)

**Period:** 1 December 2010 to 9 December 2011

**Records:** 541,909

**Licence:** Creative Commons Attribution 4.0 International (CC BY 4.0)

Dataset link: https://archive.ics.uci.edu/dataset/352/online+retail

The dataset contains historical transaction records from a UK-based online retailer.

## Project Structure

```text
Sales_Revenue_Dashboard/
│
├── app.py
├── dashboard/
│   ├── __init__.py
│   ├── loader.py
│   ├── validation.py
│   ├── normalise.py
│   ├── classify.py
│   ├── duplicates.py
│   ├── filters.py
│   ├── metrics.py
│   ├── charts.py
│   └── ui.py
│
├── data/
│   └── Online Retail.xlsx
│
├── tests/
│   ├── __init__.py
│   └── test_dashboard.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/ramsha3185/Sales_Revenue_Dashboard-.git
```

### 2. Open the project folder

```bash
cd Sales_Revenue_Dashboard-
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the dashboard

```bash
streamlit run app.py
```

## Testing

The project includes automated tests using pytest.

Latest recorded test results:

- Total tests: 13
- Passed: 13
- Failed: 0

Run the tests with:

```bash
pytest
