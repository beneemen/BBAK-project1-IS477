"""STEP 2: clean each raw dataset and save the result to data/cleaned.

Every cleaning function prints its quality checks (rows, missing values, duplicate keys).
"""
import numpy as np, pandas as pd
from config import *


def report(name, df, key):
    print(f"  {name:28s} rows={len(df):5d}  missing cells={int(df.isna().sum().sum()):3d}  duplicate keys={int(df.duplicated(key).sum())}")


def clean_zillow():
    """Monthly state ZHVI (wide, one column per month) -> annual average per state (long). DC is removed."""
    if not ZILLOW_RAW.exists():
        if ZILLOW_CLEAN.exists():
            print(f"  Zillow raw file not found; using the committed cleaned file {ZILLOW_CLEAN.name}")
            return
        raise SystemExit(f"Missing {ZILLOW_RAW} - restore it with: git checkout -- data/raw/zillow_home_values_raw.csv")
    df = pd.read_csv(ZILLOW_RAW)
    date_cols = [c for c in df.columns if c.startswith(tuple(str(y) for y in range(START_YEAR, END_YEAR + 1)))]
    df = df[["RegionName"] + date_cols].melt(id_vars="RegionName", var_name="Date", value_name="Home_Value")
    df["Year"] = df["Date"].str[:4].astype(int)          # column names start with the year, e.g. 2015-01-31
    df = (df.groupby(["RegionName", "Year"], as_index=False)["Home_Value"].mean()
            .rename(columns={"RegionName": "State", "Home_Value": "Avg_Home_Values"}))
    df = df[df["State"] != "District of Columbia"]          # analysis is limited to the 50 states
    report("Zillow", df, ["State", "Year"]); df.to_csv(ZILLOW_CLEAN, index=False)


def clean_census():
    """ACS median household income: numeric income, readable names, FIPS as 2-character text."""
    df = pd.read_csv(CENSUS_RAW, dtype={"state": str}).rename(columns={
        "NAME": "state_name", "B19013_001E": "median_household_income", "state": "state_fips"})
    df["median_household_income"] = pd.to_numeric(df["median_household_income"], errors="coerce")
    df.loc[df["median_household_income"] <= 0, "median_household_income"] = np.nan   # invalid Census codes
    df["state_name"] = df["state_name"].str.strip()
    df["state_fips"] = df["state_fips"].astype(str).str.zfill(2)
    report("Census income", df, ["state_fips", "year"]); df.to_csv(CENSUS_CLEAN, index=False)


def clean_unemployment():
    """Monthly state unemployment -> annual mean per state."""
    m = pd.read_csv(UNEMP_RAW, dtype={"state_fips": str}, parse_dates=["date"])
    m["unemployment_rate"] = pd.to_numeric(m["unemployment_rate"], errors="coerce")
    df = (m.groupby(["state_fips", "state_abbr", "state_name", "year"], as_index=False)["unemployment_rate"].mean().round(2))
    report("Unemployment (annual)", df, ["state_name", "year"]); df.to_csv(UNEMP_CLEAN, index=False)


def clean_mortgage():
    """Weekly 30-year rate -> monthly averages and annual averages (annual = mean of the weekly values)."""
    w = pd.read_csv(MORTGAGE_RAW, parse_dates=["observation_date"])
    w["year"], w["month"] = w.observation_date.dt.year, w.observation_date.dt.month
    monthly = (w.groupby(["year", "month"], as_index=False).MORTGAGE30US.mean()
                 .rename(columns={"MORTGAGE30US": "monthly_average"}).round({"monthly_average": 3}))
    annual = (w.groupby("year", as_index=False).MORTGAGE30US.agg(mortgage_rate="mean", n_weeks="count").round({"mortgage_rate": 3}))
    report("Mortgage (monthly)", monthly, ["year", "month"]); report("Mortgage (annual)", annual, ["year"])
    monthly.to_csv(MORTGAGE_MONTHLY, index=False); annual.to_csv(MORTGAGE_ANNUAL, index=False)


def clean_cpi():
    """Monthly CPI-U (not seasonally adjusted) -> annual average and the factor that converts dollars to 2024 dollars."""
    c = pd.read_csv(CPI_RAW, parse_dates=["observation_date"]); c["year"] = c.observation_date.dt.year
    annual = c.groupby("year", as_index=False).CPIAUCNS.agg(cpi="mean", n_months="count")
    assert annual.n_months.eq(12).all(), "CPI file has incomplete years"
    annual["factor_to_base_year"] = annual.loc[annual.year == BASE_YEAR, "cpi"].iloc[0] / annual.cpi
    report("CPI-U (annual)", annual, ["year"]); annual.to_csv(CPI_ANNUAL, index=False)


if __name__ == "__main__":
    ensure_dirs(); print("Cleaning datasets")
    for f in (clean_zillow, clean_census, clean_unemployment, clean_mortgage, clean_cpi): f()
    print("Cleaned files saved to", CLEANED)
