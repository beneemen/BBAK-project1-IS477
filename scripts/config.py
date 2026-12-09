"""Shared paths and constants for the housing / economic conditions pipeline."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEANED = ROOT / "data" / "cleaned"
INTEGRATED = ROOT / "data" / "integrated"
FIGURES = ROOT / "outputs" / "figures"
TABLES = ROOT / "outputs" / "tables"

START_YEAR, END_YEAR = 2015, 2024
BASE_YEAR = 2024  # dollars are expressed in 2024 terms

# Raw inputs (data/raw)
ZILLOW_RAW = RAW / "zillow_home_values_raw.csv"          # manual download from Zillow Research; stored in data/raw (see README)
CENSUS_RAW = RAW / "census_income_raw.csv"
UNEMP_RAW = RAW / "state_unemployment_monthly_2015_2024.csv"
MORTGAGE_RAW = RAW / "MORTGAGE30US.csv"
CPI_RAW = RAW / "CPIAUCNS.csv"

# Cleaned outputs (data/cleaned)
ZILLOW_CLEAN = CLEANED / "zillow_home_values_cleaned.csv"
CENSUS_CLEAN = CLEANED / "census_income_cleaned.csv"
UNEMP_CLEAN = CLEANED / "state_unemployment_annual_2015_2024.csv"
MORTGAGE_MONTHLY = CLEANED / "mortgage30us_monthly_2015_2024.csv"
MORTGAGE_ANNUAL = CLEANED / "mortgage30us_annual_2015_2024.csv"
CPI_ANNUAL = CLEANED / "cpi_annual_2015_2024.csv"

# Integrated dataset (data/integrated)
INTEGRATED_CSV = INTEGRATED / "integrated_housing_economic_2015_2024.csv"


def ensure_dirs():
    for d in (RAW, CLEANED, INTEGRATED, FIGURES, TABLES):
        d.mkdir(parents=True, exist_ok=True)
