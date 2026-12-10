# Integration and Data Quality Documentation

This document records how each dataset was assessed and cleaned, how the datasets were integrated, and why each decision was made. The steps are implemented in `scripts/02_clean_data.py` and `scripts/03_integrate_data.py`, and explained step by step in `notebooks/Integration_and_Analysis.ipynb`.

## Integration Feasibility

Integrating these five datasets was feasible because they contain compatible information about U.S. states and years between 2015 and 2024. Although the original datasets differ in format and reporting frequency, their variables can be standardized into a common annual structure.

The Zillow dataset provides monthly home value estimates for each state, while the unemployment and CPI datasets provide monthly observations. The mortgage dataset contains weekly observations, and the Census dataset provides annual household income estimates. We converted the monthly and weekly datasets into annual averages so they could be compared with the annual Census data.

Geographic identifiers also made integration possible. The state-level datasets contain state names or FIPS codes that can be standardized and used to match records. The mortgage rate and CPI datasets represent national values rather than individual states, so they can be matched using the year alone.

We used the cleaned Zillow dataset as the base table because home value is the main outcome variable in our research. It contains 50 states across 10 years, giving us 500 expected state-year records. The other datasets provide additional economic information that can be matched to these records.

Some differences still needed to be addressed before integration. The District of Columbia and Puerto Rico were excluded because our analysis focuses on the 50 states. Additionally, standard ACS one-year income estimates were unavailable for 2020, so those values remain missing rather than being estimated.

Overall, the datasets were suitable for integration because their geographic identifiers, time periods, and variables could be standardized into a consistent state-year structure. The use of annual averages and validated joins allowed us to combine the datasets while preserving the intended scope of our research.


## 1. Data quality assessment

Each dataset was checked for structure, missing values, duplicate keys, data types, and coverage of the 2015–2024 window.

| Dataset | Raw structure | Quality findings | Action and rationale |
|---|---|---|---|
| Zillow ZHVI | One row per state, one column per month, back to 2000, plus ID columns | Extra columns and years outside 2015–2024 | Keep only `RegionName` and the 2015–2024 month columns, reshape to one row per state-month, and average to one row per state-year, so it matches the unit of analysis. DC is removed so the analysis covers the 50 states. Result: 500 rows (50 × 10), no missing values or duplicates. |
| Census ACS B19013 | 468 rows: 52 areas (50 states, DC, Puerto Rico) × 9 years | Income values stored as text; 2020 absent (standard 2020 ACS 1-year estimates were not released) | Convert income to numeric and treat non-positive values as missing; strip whitespace from names; store FIPS as 2-character text so `06` is not read as `6`. 2020 is left missing instead of estimated. |
| FRED state unemployment | 6,120 monthly rows: 51 areas × 120 months | No missing values or duplicates; highest value is Nevada, April 2020 (30.5%), a real COVID-19 spike | Keep the spike (it is real, not an error). Average months to annual values so it lines up with the annual datasets. 510 annual rows. |
| FRED MORTGAGE30US | 521 weekly observations, 2015-01-08 to 2024-12-26 | No missing values or duplicate dates | Average weekly rates to one rate per year. The series is national, so it can only be joined on year. |
| FRED CPIAUCNS | 120 monthly observations (10 complete years) | No missing values | Average to annual CPI and compute the factor that converts each year's dollars to 2024 dollars. The script stops if any year is incomplete. |

**Alaska, March 2019:** The original Zillow dataset contains one missing monthly home value for Alaska in March 2019. The other 11 months of that year contain valid values. During cleaning, pandas calculates the annual average using the available non-missing observations, so the 2019 Alaska value represents the average of the remaining 11 months rather than all 12 months. We retained this annual value instead of removing the entire year or estimating the missing month. This allows Alaska to remain in the dataset while making the missing observation transparent. The resulting annual value is therefore based on 11 months of data rather than a complete year.

## 2. Integration steps and rationale

| Step | Operation | Rationale |
|---|---|---|
| 1 | Use the cleaned Zillow table (50 states × 10 years) as the base table | It is the main outcome variable and defines the sample of states and years. |
| 2 | Join annual unemployment on state name + year (`validate="1:1"`) | Both sources provide one value per state and year. A one-to-one check makes the join fail if it would duplicate rows. |
| 3 | Join median household income on state FIPS code + year (`validate="1:1"`) | FIPS codes are more reliable than names for matching Census data. Names were already standardized. |
| 4 | Join annual mortgage rate and CPI factor on year (`validate="m:1"`) | These are national series. The same value applies to every state in a year. |
| 5 | Compute `value_to_income` = home value ÷ median household income, and 2024-dollar versions of home value and income | The ratio answers research question 4. Inflation adjustment makes dollar values comparable across years, as listed in the project constraints. |
| 6 | Run integrity checks (script stops if any fail) | 500 rows; 50 states and 10 years; no duplicate state-year rows; no missing home value, unemployment, or mortgage values; income missing only in 2020. |

## 3. Decisions that affect the results

- **DC and Puerto Rico are excluded.** Zillow is the base table. DC is removed in the Zillow cleaning step, and Puerto Rico is not in the Zillow state data. DC appears in the Census and unemployment data and is dropped by the join.
- **2020 income is missing, not imputed.** Any estimate would be a guess, so the 2020 rows stay with income blank. Income-based results (research questions 2 and 4, and the real-dollar income measures) use 9 years; all other results use 10.
- **Annual averages hide within-year movement.** We lose short-term changes in exchange for a common state-year unit across datasets.
- **Annual mortgage rate is the mean of the weekly rates.** An average of the monthly averages differs by at most 0.017 percentage points, so the choice does not change any result.
- **One national CPI is used for all states.** Regional price differences are not captured.
- **Zillow values are estimates, not sale prices.**

## 4. Remaining limitations

Relationships are associations, not causal effects. Housing supply, population change, and construction costs are not in the data. National averages in the analysis are simple means across states, not population-weighted.

## 5. Post-Integration Data Quality Assessment

After integrating the five datasets, we performed an additional assessment of the final integrated dataset. The purpose was to determine whether the integration process preserved the original source values and produced a complete, timely, and consistent dataset. We evaluated the results using four dimensions of data quality.

### Accuracy

We compared the values in the integrated dataset with their corresponding cleaned source datasets. This included home values from Zillow, median household income from the Census, unemployment rates, and national mortgage rates. We also checked the formulas used to calculate the home value-to-income ratio and inflation-adjusted values.

The comparison helps identify incorrect matches or calculation errors introduced during integration. The assessment also checks that national mortgage rates and CPI conversion factors are matched to the correct year. These checks verify consistency with the source data, but they cannot independently establish the absolute accuracy of the original Zillow estimates or Census survey estimates.

### Completeness

The integrated dataset is expected to contain 500 records representing 50 states across 10 years. We checked the number of records and examined missing values in each column.

The expected missing values are the 50 median household income observations for 2020. The home value-to-income ratio and inflation-adjusted household income are also missing for those records because they depend on household income. These gaps are expected because standard ACS one-year estimates were not released for 2020. Home values, unemployment rates, and mortgage rates should not contain missing values.

### Timeliness

We checked that the integrated dataset covers the full 2015–2024 study period and that the source datasets contain the expected annual observations. Monthly Zillow, unemployment, and CPI observations were converted into annual averages, while weekly mortgage rates were also converted into annual averages. Census household income was already reported annually.

This common annual structure allows observations to be compared by year. However, annual averages do not capture every short-term change that occurred within individual months or weeks.

### Consistency

We checked that the final dataset contains one record for each state and year, with no duplicate state-year combinations. We also checked that state names, abbreviations, and FIPS codes are consistently represented.

Because mortgage rates and CPI conversion factors are national measurements, their values should be identical across all states within the same year. We checked this relationship in the integrated dataset. We also verified that the final dataset contains the expected 11 columns and that inflation-adjusted monetary values use 2024 dollars.

The assessment is performed by `scripts/05_assess_quality.py`, which runs automatically as the last step of `run_all.py`. It compares integrated values with the cleaned source datasets, checks expected missing values and annual coverage, and evaluates the structure of the final dataset. The script saves a text report and a CSV containing the individual checks and their results in the `outputs/` folder.
