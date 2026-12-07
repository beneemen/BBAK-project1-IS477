# Data Dictionary

## Dataset Overview
- **Dataset:** integrated_housing_economic_2015_2024.csv
- **Number of observations:** 500
- **Number of variables:** 11
- **Geographic coverage:** All 50 U.S. states
- **Temporal coverage:** 2015–2024
- **Unit of observation:** One state per year
- **Primary key:** Combination of state_fips and year
- **File format:** CSV

## Variable Definitions
| Variable | Data Type | Description | Unit / Format | Source |
|---|---|---|---|---|
| state_name | String | Full name of the U.S. state | Text | Geographic identifier |
| state_abbr | String | Two-letter state abbreviation | Text (e.g., AL) | Geographic identifier |
| state_fips | String | Unique two-digit Federal Information Processing Standards state code | Two-digit code (e.g., 01) | Geographic identifier |
| year | Integer | Year associated with the observation | YYYY | All datasets |
| home_value | Float | Annual average of the monthly Zillow Home Value Index | Nominal USD | Zillow |
| median_household_income | Float | Annual median household income for each state | Nominal USD | ACS |
| unemployment_rate | Float | Annual average of monthly state unemployment rates | Percentage (%) | FRED / BLS |
| mortgage_rate | Float | Annual average of the national 30-year fixed mortgage rate | Percentage (%) | FRED / Freddie Mac |
| value_to_income | Float | Ratio of typical home value to median household income | Unitless ratio | Derived |
| home_value_real | Float | Typical home value adjusted for inflation | 2024 USD | Derived using CPI |
| income_real | Float | Median household income adjusted for inflation | 2024 USD | Derived using CPI |

## Derived Variables
- **value_to_income:** Calculated by dividing home_value by median_household_income.
- **home_value_real:** Calculated by adjusting home_value for inflation using the Consumer Price Index.
- **income_real:** Calculated by adjusting median_household_income for inflation using the Consumer Price Index.

## Missing Values
The median_household_income variable contains 50 missing values corresponding to 2020 because standard ACS one-year estimates were not released for that year.
Consequently, value_to_income and income_real also contain 50 missing values each. These values are preserved as empty fields in the CSV rather than replaced with estimated values.

## Additional Notes
- State FIPS codes should be treated as strings to preserve leading zeros.
- Mortgage rates represent national values and are repeated across states within each year.
- Nominal dollar values are not adjusted for inflation, while real dollar values are expressed in 2024 dollars.
- Each state-year combination should appear exactly once in the integrated dataset.
