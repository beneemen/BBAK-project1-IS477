"""STEP 3: integrate the cleaned datasets into one state-year table with integrity checks.

Join plan (Zillow is the base table, so the result has the 50 states x 10 years):
  1. unemployment  -> on state name + year      (one-to-one)
  2. income        -> on state FIPS + year      (one-to-one)
  3. mortgage rate -> on year                   (many-to-one; national series)
  4. CPI factor    -> on year                   (many-to-one; national series)
"""
import pandas as pd
from config import *


def build():
    z = pd.read_csv(ZILLOW_CLEAN).rename(columns={"State": "state_name", "Year": "year", "Avg_Home_Values": "home_value"})
    inc = pd.read_csv(CENSUS_CLEAN, dtype={"state_fips": str})
    un = pd.read_csv(UNEMP_CLEAN, dtype={"state_fips": str})
    mort = pd.read_csv(MORTGAGE_ANNUAL)[["year", "mortgage_rate"]]
    cpi = pd.read_csv(CPI_ANNUAL)[["year", "factor_to_base_year"]]
    inc["state_fips"] = inc.state_fips.str.zfill(2)

    df = (z.merge(un[["state_name", "state_fips", "state_abbr", "year", "unemployment_rate"]], on=["state_name", "year"], how="left", validate="1:1")
            .merge(inc[["state_fips", "year", "median_household_income"]], on=["state_fips", "year"], how="left", validate="1:1")
            .merge(mort, on="year", how="left", validate="m:1")
            .merge(cpi, on="year", how="left", validate="m:1"))

    df["value_to_income"] = df.home_value / df.median_household_income
    df["home_value_real"] = df.home_value * df.factor_to_base_year      # 2024 dollars
    df["income_real"] = df.median_household_income * df.factor_to_base_year
    cols = ["state_name", "state_abbr", "state_fips", "year", "home_value", "median_household_income", "unemployment_rate",
            "mortgage_rate", "value_to_income", "home_value_real", "income_real"]
    return df[cols]


def check(df):
    years = END_YEAR - START_YEAR + 1
    assert len(df) == 50 * years and df.state_name.nunique() == 50 and df.year.nunique() == years, "expected 50 states x 10 years"
    assert not df.duplicated(["state_name", "year"]).any(), "duplicate state-year rows"
    assert df.unemployment_rate.notna().all() and df.mortgage_rate.notna().all() and df.home_value.notna().all()
    assert set(df[df.median_household_income.isna()].year) == {2020}, "income should be missing only for 2020"


if __name__ == "__main__":
    ensure_dirs(); df = build(); check(df); df.to_csv(INTEGRATED_CSV, index=False)
    print(f"Integrated dataset: {len(df)} rows ({df.state_name.nunique()} states x {df.year.nunique()} years) -> {INTEGRATED_CSV.relative_to(ROOT)}")
    print("Missing values by column (income is missing for 2020 only):"); print(df.isna().sum()[lambda s: s > 0].to_string())
