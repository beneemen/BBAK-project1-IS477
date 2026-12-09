
"""STEP 5: assess the quality of the integrated dataset."""

import pandas as pd
import numpy as np
from config import *


REPORT = ROOT / "outputs" / "data_quality_assessment.txt"
CSV_REPORT = ROOT / "outputs" / "data_quality_assessment.csv"

results = []


def check(dimension, name, passed, evidence):
    results.append({
        "dimension": dimension,
        "check": name,
        "status": "PASS" if passed else "FAIL",
        "evidence": str(evidence)
    })


def matches(a, b):
    return np.allclose(
        np.asarray(a, dtype=float),
        np.asarray(b, dtype=float),
        atol=0.001,
        rtol=0,
        equal_nan=True
    )


def main():

    # Load the integrated and cleaned datasets.
    df = pd.read_csv(
        INTEGRATED_CSV,
        dtype={"state_fips": str}
    )

    zillow = pd.read_csv(ZILLOW_CLEAN)

    income = pd.read_csv(
        CENSUS_CLEAN,
        dtype={"state_fips": str}
    )

    unemployment = pd.read_csv(UNEMP_CLEAN)
    mortgage = pd.read_csv(MORTGAGE_ANNUAL)
    cpi = pd.read_csv(CPI_ANNUAL)

    df["state_fips"] = df["state_fips"].str.zfill(2)
    income["state_fips"] = income["state_fips"].str.zfill(2)

    # ---------------------------------------
    # ACCURACY
    # ---------------------------------------

    # Compare integrated home values with Zillow.
    zillow = zillow.rename(columns={
        "State": "state_name",
        "Year": "year",
        "Avg_Home_Values": "source_home_value"
    })

    joined = df.merge(
        zillow,
        on=["state_name", "year"],
        how="left",
        validate="one_to_one"
    )

    check(
        "Accuracy",
        "Integrated home values match Zillow",
        matches(
            joined["home_value"],
            joined["source_home_value"]
        ),
        "Compared all integrated home values with cleaned Zillow values."
    )

    # Compare integrated income with Census.
    joined = df.merge(
        income[[
            "state_fips",
            "year",
            "median_household_income"
        ]],
        on=["state_fips", "year"],
        how="left",
        suffixes=("", "_source"),
        validate="one_to_one"
    )

    check(
        "Accuracy",
        "Integrated income matches Census",
        matches(
            joined["median_household_income"],
            joined["median_household_income_source"]
        ),
        "Compared income values using state FIPS codes and year."
    )

    # Compare unemployment values.
    joined = df.merge(
        unemployment[[
            "state_name",
            "year",
            "unemployment_rate"
        ]],
        on=["state_name", "year"],
        how="left",
        suffixes=("", "_source"),
        validate="one_to_one"
    )

    check(
        "Accuracy",
        "Integrated unemployment matches its source",
        matches(
            joined["unemployment_rate"],
            joined["unemployment_rate_source"]
        ),
        "Compared state-year unemployment values."
    )

    # Compare mortgage rates.
    joined = df.merge(
        mortgage[["year", "mortgage_rate"]],
        on="year",
        how="left",
        suffixes=("", "_source"),
        validate="many_to_one"
    )

    check(
        "Accuracy",
        "Integrated mortgage rates match their source",
        matches(
            joined["mortgage_rate"],
            joined["mortgage_rate_source"]
        ),
        "Compared annual mortgage rates by year."
    )

    # Check calculated variables using the CPI factors.
    joined = df.merge(
        cpi[["year", "factor_to_base_year"]],
        on="year",
        how="left",
        validate="many_to_one"
    )

    expected_ratio = (
        joined["home_value"]
        / joined["median_household_income"]
    )

    expected_home_real = (
        joined["home_value"]
        * joined["factor_to_base_year"]
    )

    expected_income_real = (
        joined["median_household_income"]
        * joined["factor_to_base_year"]
    )

    calculations_match = (
        matches(joined["value_to_income"], expected_ratio)
        and matches(joined["home_value_real"], expected_home_real)
        and matches(joined["income_real"], expected_income_real)
    )

    check(
        "Accuracy",
        "Calculated variables match their formulas",
        calculations_match,
        "Checked the affordability ratio and both inflation-adjusted columns."
    )

    # ---------------------------------------
    # COMPLETENESS
    # ---------------------------------------

    missing = df.isna().sum()

    expected_missing = {
        "median_household_income": 50,
        "value_to_income": 50,
        "income_real": 50
    }

    expected_missing_match = all(
        int(missing.get(column, 0)) == count
        for column, count in expected_missing.items()
    )

    required_columns_complete = all(
        int(missing.get(column, 0)) == 0
        for column in [
            "home_value",
            "unemployment_rate",
            "mortgage_rate",
            "home_value_real"
        ]
    )

    missing_income_years = sorted(
        df.loc[
            df["median_household_income"].isna(),
            "year"
        ].unique().tolist()
    )

    completeness_match = (
        expected_missing_match
        and required_columns_complete
        and missing_income_years == [2020]
    )

    check(
        "Completeness",
        "Missing values are limited to the expected 2020 income gap",
        completeness_match,
        f"Missing values: {missing[missing > 0].to_dict()}"
    )

    # ---------------------------------------
    # TIMELINESS
    # ---------------------------------------

    expected_years = list(
        range(START_YEAR, END_YEAR + 1)
    )

    actual_years = sorted(
        df["year"].unique().tolist()
    )

    check(
        "Timeliness",
        "Integrated dataset covers 2015 through 2024",
        actual_years == expected_years,
        f"Years included: {actual_years}"
    )

    
    # Check annual coverage in the source datasets.
    # Census does not include 2020, so it is excluded from this check.
    income_expected_years = [
        year for year in expected_years if year != 2020
    ]

    source_years_match = (
        sorted(zillow["year"].unique().tolist()) == expected_years
        and sorted(income["year"].unique().tolist()) == income_expected_years
        and sorted(unemployment["year"].unique().tolist()) == expected_years
        and sorted(mortgage["year"].unique().tolist()) == expected_years
        and sorted(cpi["year"].unique().tolist()) == expected_years
    )

    check(
        "Timeliness",
        "All cleaned sources cover their expected years",
        source_years_match,
        (
            f"Expected Census years: {income_expected_years}; "
            f"actual Census years: "
            f"{sorted(income['year'].unique().tolist())}. "
            "Census 2020 is excluded because it is unavailable "
            "in the source dataset."
        )
    )

    # ---------------------------------------
    # CONSISTENCY
    # ---------------------------------------

    no_duplicates = not df.duplicated(
        ["state_name", "year"]
    ).any()

    dimensions_match = (
        len(df) == 500
        and df["state_name"].nunique() == 50
        and df["year"].nunique() == 10
        and no_duplicates
    )

    check(
        "Consistency",
        "Dataset contains 500 unique state-year records",
        dimensions_match,
        f"Rows: {len(df)}; states: {df['state_name'].nunique()}; "
        f"years: {df['year'].nunique()}; "
        f"duplicates: {df.duplicated(['state_name', 'year']).sum()}"
    )

    # Check state identifiers.
    fips_valid = (
        df["state_fips"]
        .str.fullmatch(r"\d{2}")
        .all()
    )

    identifiers_complete = df[
        ["state_name", "state_abbr", "state_fips"]
    ].notna().all().all()

    check(
        "Consistency",
        "State identifiers are complete and FIPS codes have two digits",
        fips_valid and identifiers_complete,
        f"Two-digit FIPS codes: {fips_valid}; "
        f"identifiers complete: {identifiers_complete}."
    )

    # Check national mortgage rates are the same across states each year.
    mortgage_consistent = (
        df.groupby("year")["mortgage_rate"]
        .nunique()
        .le(1)
        .all()
    )

    check(
        "Consistency",
        "National mortgage rates are consistent across states",
        mortgage_consistent,
        "Each year has one national mortgage rate shared across states."
    )

    # Check national CPI factors are the same across states each year.
    joined = df.merge(
        cpi[["year", "factor_to_base_year"]],
        on="year",
        validate="many_to_one"
    )

    cpi_consistent = (
        joined.groupby("year")["factor_to_base_year"]
        .nunique()
        .le(1)
        .all()
    )

    check(
        "Consistency",
        "CPI conversion factors are consistent across states",
        cpi_consistent,
        "Each year has one national CPI conversion factor."
    )

    # ---------------------------------------
    # SAVE REPORTS
    # ---------------------------------------

    results_df = pd.DataFrame(results)

    REPORT.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    results_df.to_csv(
        CSV_REPORT,
        index=False
    )

    lines = [
        "POST-INTEGRATION DATA QUALITY ASSESSMENT",
        f"Dataset: {INTEGRATED_CSV.name}",
        f"Total checks: {len(results_df)}",
        ""
    ]

    for dimension in [
        "Accuracy",
        "Completeness",
        "Timeliness",
        "Consistency"
    ]:

        lines.append(dimension.upper())

        section = results_df[
            results_df["dimension"] == dimension
        ]

        for _, row in section.iterrows():
            lines.append(
                f"[{row['status']}] {row['check']}"
            )
            lines.append(
                f"  {row['evidence']}"
            )

        lines.append("")

    failures = int(
        (results_df["status"] == "FAIL").sum()
    )

    lines.append(
        f"Summary: {len(results_df) - failures}/"
        f"{len(results_df)} checks passed; "
        f"{failures} failed."
    )

    REPORT.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print("\n".join(lines))
    print(f"\nSaved report: {REPORT}")
    print(f"Saved CSV: {CSV_REPORT}")

    if failures:
        raise SystemExit(
            "Some quality checks failed. Review the report."
        )


if __name__ == "__main__":
    main()
