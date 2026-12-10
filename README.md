# Housing Prices and Economic Conditions in the United States (2015–2024)

IS 477 course project. We study how median household income, unemployment, and mortgage rates relate to typical home values across the 50 U.S. states from 2015 to 2024. Our results are associations, not causal effects.

**Contributors:** Krissy Ho, Amanda Dorado, BJ Mensah, Ben Liang

## Research questions
1. How have typical home values changed across U.S. states from 2015 to 2024?
2. What relationship exists between median household income and typical home values across states and years?
3. How are state unemployment rates associated with typical home values?
4. Which states experienced the largest changes in the ratio of typical home value to median household income?

### Contributions by project partner:

#### Amanda: 

My initial contributions focused on data documentation and the acquisition and cleaning of U.S. Census household income data. I helped develop the data dictionary and metadata documentation and contributed to several sections of the README including Data Profile, Data Quality, Data Cleaning, Findings, Future Work, Challenges, Reproducing, and References. Toward the end of the project, I focused on improving reproducibility, verifying the workflow in a separate environment, and reviewing the repository to ensure it met the final project requirements.

#### Ben: 

Initially cleaned mortgage rate data. When datasets were ready for use, then integrated and analyzed all of them. After integration and analysis, reorganized the repository to be cleaner, follow more functional structure and added the scripts to run each step. Provided a run all script that runs through the entire workflow, running every single script to go through each step of the workflow. Then, wrote parts of the readme in terms of introduction, research questions, workflow, repository layout, data sources, and details on integration and data quality. Worked with project partners to do several rounds of final refinement regarding wording in readme, some technical issues, and added a data quality assessment portion to the workflow.

#### BJ:

Initially, I collected and cleaned the FRED state unemployment data for all 50 states and DC, converting monthly rates into annual averages for integration, and wrote my sections of the status report. Toward the end of the project, I added SHA-256 integrity checks to the data collection step so the workflow verifies every raw file before cleaning, flags changes in newly downloaded source data, and runs from acquisition through analysis with `run_all.py`. I also recorded the exact package versions in `requirements-freeze.txt`, tested the full workflow on a fresh copy of the repository, and reviewed the repository for licensing and documentation issues.

#### Krissy:
Initially, I focused on collecting and cleaning the Zillow Home Value Index (ZHVI) dataset. This involved removing unnecessary columns, filtering the data to our selected time period, and converting monthly home values into annual averages. Toward the end of the project, I worked on writing and organizing several sections of the README, including the summary, data profile, data quality, and data cleaning sections. I also researched data licensing requirements and created the licensing documentation. 


## Quick start: reproduce the results

#### Steps:
1. Clone the repository. All five raw datasets, including the Zillow file, are already stored in `data/raw/` and verified against SHA-256 checksums, so nothing needs to be downloaded.
2. Install the required packages: `pip install -r requirements.txt`.
3. Run the whole workflow, including the data quality assessment, with `python run_all.py` (see below).
4. **Optional** troubleshooting: if a raw file fails its checksum check, restore it from the repository (`git checkout -- data/raw`). If you deliberately re-downloaded data and want its changes accepted, use:

```bash
# Re-downloads the FRED datasets (the Zillow file is not re-downloaded; it is verified against its stored checksum)
python run_all.py --collect

# Intentionally accepts the current raw files as the new expected checksums
python scripts/01_collect_data.py --update-checksums
```

#### Main command
This is the command that runs the whole process:
```bash
pip install -r requirements.txt
python run_all.py  # verify/collect -> clean -> integrate -> analyze -> assess quality
```

`run_all.py` runs all five scripts in `scripts/` in order and stops with an error if any step fails. The workflow begins by verifying the integrity of the raw datasets against the SHA-256 hashes stored in `data/raw/checksums.sha256`. It then cleans, integrates, and analyzes the data. When all required raw files are available locally and match their expected checksums, no internet connection or API key is needed. When it finishes you will have:

| Output | Location |
|---|---|
| Cleaned datasets | `data/cleaned/` |
| Integrated dataset (500 rows: 50 states × 10 years) | `data/integrated/integrated_housing_economic_2015_2024.csv` |
| Result tables and a text summary | `outputs/tables/`, `outputs/analysis_summary.txt` |
| Figures | `outputs/figures/` |

For an explained, step-by-step version of the integration and analysis with interpretation of every result, open `notebooks/Integration_and_Analysis.ipynb` (run from the repo root or from `notebooks/`). It produces the same integrated dataset as the scripts.

The last step of the workflow, [05_assess_quality.py](scripts/05_assess_quality.py), assesses the quality of the integrated dataset. It stops the workflow with an error if any check fails.

It evaluates the integrated dataset for accuracy, completeness, timeliness, and consistency. It compares integrated values with the cleaned source datasets, checks expected missing values and annual coverage, and verifies that the final dataset has the expected structure. The assessment results are saved as a text report and a CSV file in the `outputs/` directory.

## Workflow

| Step | Script | What it does |
|---|---|---|
| 1. Collect and Verify | [01_collect_data.py](scripts/01_collect_data.py) | Verifies raw datasets against stored SHA-256 checksums, downloads missing files when possible, and detects changes in source data. Stops the workflow if an existing raw file fails checksum verification. |
| 2. Clean | [02_clean_data.py](scripts/02_clean_data.py) | Cleans each raw dataset, prints its quality checks, and saves the results to [data/cleaned/](data/cleaned/). |
| 3. Integrate | [03_integrate_data.py](scripts/03_integrate_data.py) | Joins the cleaned datasets by state and year, runs integrity checks, and saves results to [data/integrated/](data/integrated/). |
| 4. Analyze | [04_analyze.py](scripts/04_analyze.py) | Answers the four research questions and saves tables, figures, and a summary to [outputs/](outputs/). |
| 5. Assess Quality | [05_assess_quality.py](scripts/05_assess_quality.py) | Runs automatically as the last step of `run_all.py`. Independently evaluates the integrated dataset for accuracy, completeness, timeliness, and consistency. Saves a text report and CSV results to [outputs/](outputs/). |

Shared file paths and constants are in `scripts/config.py`.

## Repository layout

```
run_all.py                 verifies data and runs the whole workflow
requirements.txt           minimum Python package versions
requirements-freeze.txt    exact package versions tested on macOS
data/
  raw/   original files as downloaded from data sources
    checksums.sha256       expected SHA-256 hashes for the five raw datasets
  cleaned/                 one cleaned file per dataset
  integrated/              final state-year dataset
scripts/                   collect and verify, clean, integrate, analyze, config
notebooks/
  Integration_and_Analysis.ipynb   explained version of steps 3-4
  original/                        the team's original exploration and cleaning notebooks, kept for provenance
outputs/                   tables, figures, analysis_summary.txt
docs/                      project plan, status reports, integration and data quality documentation
```

## Data sources

| Dataset | Source | Raw file | Used as |
|---|---|---|---|
| Zillow Home Value Index (ZHVI), monthly by state | [Zillow Research](https://www.zillow.com/research/data/) | [data/raw/zillow_home_values_raw.csv](data/raw/zillow_home_values_raw.csv) | `home_value` (annual average) |
| ACS 1-year median household income, table B19013 | [U.S. Census Bureau](https://data.census.gov/) via the Census API | [data/raw/census_income_raw.csv](data/raw/census_income_raw.csv) | `median_household_income` |
| State unemployment rates (monthly, seasonally adjusted, series `<ST>UR`) | [FRED](https://fred.stlouisfed.org/) (BLS) | [data/raw/state_unemployment_monthly_2015_2024.csv](data/raw/state_unemployment_monthly_2015_2024.csv) | `unemployment_rate` (annual average) |
| 30-Year Fixed Rate Mortgage Average (`MORTGAGE30US`, weekly) | [FRED](https://fred.stlouisfed.org/series/MORTGAGE30US) (Freddie Mac) | [data/raw/MORTGAGE30US.csv](data/raw/MORTGAGE30US.csv) | `mortgage_rate` (annual average, national) |
| CPI-U, all items, not seasonally adjusted (`CPIAUCNS`, monthly) | [FRED](https://fred.stlouisfed.org/series/CPIAUCNS) (BLS) | [data/raw/CPIAUCNS.csv](data/raw/CPIAUCNS.csv) | converts dollars to 2024 dollars |

All five raw datasets are stored in the [data/raw](data/raw/) folder. These datasets serve as the original inputs for our data cleaning, integration, and analysis workflow.

## Integration and data quality
#### Important:
**See [`docs/integration_and_data_quality.md`](docs/integration_and_data_quality.md) for the data quality assessment of each dataset, the cleaning and integration steps, and the rationale for each decision.** In brief:
- Zillow is the base table (50 states × 10 years). DC is removed in the Zillow cleaning step, and Puerto Rico is not in the Zillow state data, so both are excluded.
- The standard 2020 ACS 1-year estimates were not released, so income is missing for 2020. We keep those rows and leave income blank (no imputation).
- Monthly and weekly series are averaged to annual values. Mortgage rates and CPI are national and are joined on year only.
- Every join is validated as one-to-one (state-year) or many-to-one (year), and the integration script fails if any integrity check does not pass.

**Integration schema.** The [integration script](scripts/03_integrate_data.py) starts from the cleaned Zillow table and adds each cleaned dataset with a left join:

| Step | Cleaned dataset | Rows | Join key | Join type |
|---|---|---|---|---|
| Base | [Zillow home values](data/cleaned/zillow_home_values_cleaned.csv) | 500 (50 states × 10 years) | `state_name` + `year` | base table |
| 1 | [State unemployment](data/cleaned/state_unemployment_annual_2015_2024.csv) | 510 (50 states + DC × 10 years) | `state_name` + `year` | left join, one-to-one (`validate="1:1"`) |
| 2 | [Median household income](data/cleaned/census_income_cleaned.csv) | 468 (50 states + DC + Puerto Rico × 9 years) | `state_fips` + `year` | left join, one-to-one (`validate="1:1"`) |
| 3 | [Mortgage rate](data/cleaned/mortgage30us_annual_2015_2024.csv) | 10 (one per year) | `year` | left join, many-to-one (`validate="m:1"`) |
| 4 | [CPI factor](data/cleaned/cpi_annual_2015_2024.csv) | 10 (one per year) | `year` | left join, many-to-one (`validate="m:1"`) |
| Result | [Integrated dataset](data/integrated/integrated_housing_economic_2015_2024.csv) | 500 rows, 11 columns | `state_name` + `year` | DC and Puerto Rico drop out because they are not in the base table |

### SHA-256 Checksum Verification
To ensure data integrity and reproducibility, SHA-256 checksums were generated for all five raw datasets and stored in `data/raw/checksums.sha256`.

The `01_collect_data.py` script automatically verifies the raw files against their expected checksums before data cleaning and integration.
- Matching checksums confirm that the files are unchanged from their recorded versions.
- Mismatched checksums for existing local files stop the workflow to prevent the use of unexpectedly modified or corrupted data.
- Newly downloaded files with different checksums are flagged as `UPDATED/DRIFT`, indicating potential changes to the source data.
- Expected checksums can be intentionally updated using the `--update-checksums` flag.

Because external data providers may revise their datasets, downloading newer versions may produce different analytical results.

## Final report
### Housing Prices and Economic Conditions in the United States
#### Contributors 
- Krissy Ho
- Amanda Dorado
- BJ Mensah
- Ben Liang

### Summary
Housing affordability has become a big concern across the United States as home prices, household incomes, and mortgage rates have changed over the past decade. Buying a home is one of the biggest financial decisions people make, and it can become even more difficult when home prices rise faster than household incomes. Our group chose this topic because we wanted to better understand how housing values have changed over time and how different economic factors relate to these changes. 

The goal of our project was to explore the relationship between housing values and economic conditions across all 50 U.S. states from 2015 to 2024. Throughout this project, we focused on the following four research questions:

1. How have typical home values changed across U.S. states from 2015 to 2024?

2. What relationship exists between median household income and typical home values across states and years?

3. How are state unemployment rates associated with typical home values?

4. Which states experienced the largest changes in the ratio of typical home value to median household income?

To answer these questions, we collected five datasets from Zillow Research, the U.S. Census Bureau, and Federal Reserve Economic Data (FRED). These datasets included typical home values, median household income, state unemployment rates, national mortgage rates, and the Consumer Price Index (CPI). Each dataset provided different information that helped us better understand housing trends and economic conditions. We also used the CPI dataset to adjust monetary values for inflation so that we could make fairer comparisons across different years.

Since our datasets came from different sources, they had differences in structure, reporting frequency, geographic coverage, and formatting. Before combining the datasets, we reviewed their accuracy, completeness, timeliness, and consistency to identify any data quality issues. We then cleaned the datasets by standardizing state identifiers, converting data types, removing unnecessary records, and calculating annual averages for monthly and weekly data. One challenge we encountered was the lack of standard ACS one-year household income estimates for 2020. We decided to leave these values missing rather than fill them with estimates that might not accurately represent household incomes.

After cleaning the datasets, we combined them using state and year as common identifiers, or year alone for national data. Our [final integrated dataset](data/integrated/integrated_housing_economic_2015_2024.csv) contained 500 records, representing 50 states over 10 years. We also created an [automated workflow](run_all.py) that allows others to repeat the steps of our project and reproduce our results.

Our [analysis results](outputs/analysis_summary.txt) showed that home values increased considerably between 2015 and 2024. The median percentage increase across states was approximately 82%, or 38% after adjusting for inflation. We found a strong positive correlation of 0.822 between median household income and typical home values, while unemployment rates had a much weaker relationship with home values. Additionally, the average home value-to-income ratio increased from 3.54 in 2015 to 4.41 in 2024, with increases occurring in 48 of the 50 states. These findings suggest that homes have become less affordable compared to household incomes.

Overall, this project helped us better understand housing trends and why data curation is important when working with real-world data. Throughout the process, we learned how differences in data sources, formats, and availability can affect the accuracy and reliability of our results. Our findings show connections between home values and economic conditions, but this does not mean that one directly causes the other. We also learned the importance of cleaning, organizing, and documenting our data so that others can easily understand our work, reproduce our results, and build on our findings.

### Data Curation Lifecycle Model
Our project's workflow aligns with the [USGS Science Data Lifecycle Model](https://www.usgs.gov/data-management/data-lifecycle), which emphasizes effective data management throughout the research process.

- **Plan:** Established our research questions, identified relevant datasets, and determined the geographic and temporal scope of our project.
- **Acquire:** Collected five complementary datasets from Zillow, the U.S. Census Bureau, and FRED.
- **Process:** Cleaned, standardized, and integrated datasets into a consistent state-year format.
- **Analyze:** Examined relationships between housing values and economic conditions through descriptive statistics, correlations, and visualizations.
- **Preserve:** Organized datasets, scripts, and documentation within our GitHub repository to support future use.
- **Publish/Share:** Made our project documentation, datasets, methodology, and findings accessible through GitHub.

The USGS model also emphasizes three activities throughout the data lifecycle:
- **Describe (Metadata):** Documenting data sources, variables, and processing decisions.
- **Manage Quality:** Assessing data completeness, accuracy, consistency, and timeliness before and after cleaning.
- **Backup and Secure:** Using GitHub version control to maintain a history of project changes and support recovery of committed files.

Applying this model demonstrates how our project incorporates data curation practices beyond just data analysis, including documentation, quality management, reproducibility, and accessibility when working with our data.

### Data Profile
Our project uses five datasets collected from Zillow Research, the U.S. Census Bureau, and Federal Reserve Economic Data (FRED). Each dataset provides information about a different aspect of housing values or economic conditions in the United States. Since our research focuses on changes across states from 2015 to 2024, we organized our data to represent annual observations for all 50 states. All datasets are stored as CSV files, which makes them easy to access, process, and integrate using Python. We organized our data into three separate folders for raw, cleaned, and integrated datasets to keep track of the different stages of our project.

Detailed variable definitions, data types, units, sources, and missing value information are available in our [Data Dictionary](docs/data_dictionary.md).

Machine-readable dataset metadata is available in our [metadata.json](metadata.json) file, which follows the [Schema.org Dataset standard](https://schema.org/Dataset) using JSON-LD.

##### Zillow Home Value Index (ZHVI)
The Zillow Home Value Index (ZHVI) dataset was collected from [Zillow Research](https://www.zillow.com/research/data/). This dataset provides estimated typical home values across different geographic regions in the United States. We selected the state-level dataset because our research focuses on comparing housing values across states rather than individual cities or properties.

The original dataset contains 51 records and 325 columns, representing all 50 U.S. states and the District of Columbia. Of these columns, five contain geographic identifiers and 320 contain monthly home values ranging from March 2000 to October 2026. Because the file is in wide format, these 51 rows hold 16,091 state-month home values (51 regions × 320 months, with a few early months blank). The geographic identifier columns include RegionID, SizeRank, RegionName, RegionType, and StateName. We focused on the RegionName column and the monthly home values between 2015 and 2024. Since our research focuses on the 50 U.S. states, we excluded the District of Columbia and observations outside of our selected time period.

After cleaning and restructuring the dataset, we calculated annual average home values for each state. The cleaned dataset contains 500 records and three columns:

- State: Name of the state.

- Year: Year of the observation.

- Avg_Home_Values: Average home value for the state during that year, measured in U.S. dollars.

This dataset serves as the foundation of our integrated dataset because home value is the main variable in our research questions. It allows us to examine changes in housing values over time and compare them with household income and unemployment rates.

One limitation is that Zillow provides estimated home values rather than actual sale prices. Because of this, these values give us a general idea of what homes are worth in each state.

Dataset files:
- [Original Zillow dataset](data/raw/zillow_home_values_raw.csv)
- [Cleaned Zillow dataset](data/cleaned/zillow_home_values_cleaned.csv)

#### Median Household Income (ACS)
The median household income dataset was collected from the U.S. Census Bureau through the American Community Survey (ACS). Specifically, we used Table B19013, which provides estimates of median household income over the past 12 months. This dataset helps us understand the financial conditions of households across different states.

The original dataset contains 468 records covering 52 geographic areas, including all 50 states, the District of Columbia, and Puerto Rico, across nine years. The standard ACS one-year estimates were not released for 2020, which explains why the dataset does not contain observations for all ten years of our study period.

The cleaned dataset contains four columns:

- state_name: Name of the state or geographic area.

- median_household_income: Estimated median household income in U.S. dollars.

- state_fips: Two-digit geographic identification code.

- year: Year of the observation.

Unlike the Zillow dataset, the household income data was already reported annually. This meant that we did not need to calculate annual averages before integration. The state FIPS codes and year were used to match income records with the other datasets.

By comparing median household income with typical home values, we can see whether household incomes have kept up with rising home prices. We can also use this data to calculate the home value-to-income ratio for each state and year where income data is available.

Since the ACS collects information through surveys, the reported income values are estimates rather than exact amounts for every household.

Dataset files:
- [Original household income dataset](data/raw/census_income_raw.csv)
- [Cleaned household income dataset](data/cleaned/census_income_cleaned.csv)

#### State Unemployment Rates
The state unemployment dataset was collected from [Federal Reserve Economic Data (FRED)](https://fred.stlouisfed.org/), with the original data coming from the U.S. Bureau of Labor Statistics (BLS). This dataset includes monthly unemployment rates for each state, adjusted for seasonal changes. The unemployment rate measures the percentage of people in the labor force who are unemployed and actively looking for work.

The original dataset contains 6,120 records covering all 50 states and the District of Columbia over 120 months from 2015 to 2024. Each row shows the unemployment rate for a specific state or district and month.

After calculating annual averages, the cleaned dataset contains 510 records and five columns:

- state_fips: Two-digit geographic identification code.

- state_abbr: Two-letter state abbreviation.

- state_name: Full name of the state.

- year: Year of the observation.

- unemployment_rate: Average annual unemployment rate, expressed as a percentage.

This dataset helps us understand employment trends across states and see whether states with higher or lower unemployment rates typically have different home values. It also helps us look at how economic conditions changed during major events, such as the COVID-19 pandemic.

One limitation of using annual averages is that they may not fully capture large changes in unemployment throughout the year. However, using annual averages makes it easier to compare unemployment rates with our other datasets.

Dataset files:
- [Original unemployment dataset](data/raw/state_unemployment_monthly_2015_2024.csv)
- [Cleaned unemployment dataset](data/cleaned/state_unemployment_annual_2015_2024.csv)

#### 30-Year Fixed Rate Mortgage Average
The mortgage rate dataset was collected from [FRED](https://fred.stlouisfed.org/series/MORTGAGE30US), with the original data provided by Freddie Mac. The dataset contains weekly averages of 30-year fixed mortgage interest rates in the United States.

The original dataset contains 521 weekly observations from January 2015 to December 2024. It contains two columns, observation_date and MORTGAGE30US, which represent the date of each observation and the corresponding mortgage interest rate.

We created both monthly and annual versions of this dataset. The monthly dataset contains 120 records, while the annual dataset contains 10 records. The annual dataset was used for integration and contains three columns:

- year: Year of the observation.

- mortgage_rate: Average annual mortgage interest rate, expressed as a percentage.

- n_weeks: Number of weekly observations used to calculate the annual average.

Mortgage rates help us understand housing affordability because they affect how much it costs to borrow money to buy a home. Higher mortgage rates can lead to more expensive monthly payments, even if home values stay the same.

Unlike our other datasets, mortgage rates are reported nationally rather than by state. Because of this, all states are assigned the same mortgage rate for each year, meaning our analysis does not account for differences in mortgage rates across states.

Dataset files:
- [Original mortgage rate dataset](data/raw/MORTGAGE30US.csv)
- [Monthly mortgage rate dataset](data/cleaned/mortgage30us_monthly_2015_2024.csv)
- [Annual mortgage rate dataset](data/cleaned/mortgage30us_annual_2015_2024.csv)

#### Consumer Price Index (CPI)
The Consumer Price Index dataset was collected from [FRED](https://fred.stlouisfed.org/series/CPIAUCNS), with the original data provided by the U.S. Bureau of Labor Statistics. We used the Consumer Price Index for All Urban Consumers (CPI-U), which measures changes in the prices of consumer goods and services over time.

The original dataset contains 120 monthly observations from 2015 to 2024. It contains two columns, observation_date and CPIAUCNS, representing the observation date and corresponding CPI value.

After calculating annual averages, the cleaned dataset contains 10 records and four columns:

- year: Year of the observation.

- cpi: Average annual Consumer Price Index.

- n_months: Number of monthly observations used to calculate the annual average.

- factor_to_base_year: Conversion factor used to adjust monetary values to 2024 dollars.

We included this dataset to account for inflation when comparing home values and household incomes over time. Since the value of money changes over the years, adjusting for inflation helps us better understand how much home values have increased compared to the overall rise in prices.

Like the mortgage rate dataset, the CPI dataset provides national data rather than state-level data. Because of this, we use the same inflation adjustment for every state in a given year. One limitation is that this does not account for differences in inflation or the cost of living across states.

Dataset files:
- [Original CPI dataset](data/raw/CPIAUCNS.csv)
- [Cleaned annual CPI dataset](data/cleaned/cpi_annual_2015_2024.csv)

#### Integrated Dataset
After cleaning and standardizing the five datasets, we combined them into a single dataset containing 500 records and 11 columns. Each row represents one state during a specific year between 2015 and 2024.

The integrated dataset includes geographic identifiers, year, home value, median household income, unemployment rate, and mortgage rate. It also includes three calculated variables: the home value-to-income ratio, inflation-adjusted home value, and inflation-adjusted household income.

Organizing the data by state and year makes it easier to compare economic conditions across states and see how they have changed over time. Keeping the raw, cleaned, and integrated datasets in separate folders also makes it easier for others to follow our process and understand how the original data was changed throughout the project.

Dataset file:
- [Final integrated housing and economic dataset](data/integrated/integrated_housing_economic_2015_2024.csv)

#### Ethical and Legal Considerations
All five datasets were collected from publicly available sources and contain information at the state or national level. None of our datasets include personal information, such as names, addresses, or personal financial records. Because of this, there are fewer privacy concerns when using and sharing the data.

The median household income dataset from the U.S. Census Bureau is publicly available government data. The unemployment and CPI datasets originally provided by the Bureau of Labor Statistics (BLS) are in the public domain and can be used without specific permission. We acknowledge both organizations as the original sources of the data and follow the [Census Bureau citation guidelines](https://www.census.gov/about/policies/citation.html) and [BLS copyright guidelines](https://www.bls.gov/opub/copyright-information.htm).

The mortgage rate dataset is copyrighted by Freddie Mac and was accessed through [FRED](https://fred.stlouisfed.org/legal/). According to the FRED Terms of Use, this dataset can be used with proper attribution, subject to applicable restrictions. We acknowledge Freddie Mac as the original data provider and FRED as the platform used to obtain the data.

The Zillow Home Value Index (ZHVI) is publicly available through [Zillow Research](https://www.zillow.com/research/data/). However, after reviewing the [Zillow Terms of Use](https://www.zillow.com/corporate/terms-of-use/), we identified restrictions on data redistribution, although certain derived aggregate data may be redistributed with proper attribution. Our group consulted the course instructor regarding these restrictions and received approval to retain the original, cleaned, and integrated datasets in our GitHub repository for the final project, provided that we properly attribute Zillow and document the licensing concerns. The datasets are included to support educational use, transparency, and reproducibility. Our project's software license does not extend to Zillow's data, and the instructor's approval does not replace permission from Zillow or override its Terms of Use. Permission to publicly redistribute the original Zillow dataset has not been confirmed directly with Zillow. As required by Zillow's Terms of Use, we attribute the Zillow data in our project as follows: Data Provided by Zillow Group.

We also recognize that it is important to present our findings accurately. State-level averages do not reflect the financial situation of every individual or household, and our datasets may not capture differences in housing affordability within each state. Additionally, just because economic conditions and home values are related does not mean that one directly causes the other. These limitations should be kept in mind when reviewing and sharing our results. 

Additional information about the terms of use for each dataset can be found in our [Data Licensing documentation](DATA_LICENSE.md). Our group's original software is licensed under the [MIT License](LICENSE). This license does not apply to the third-party datasets used in our project.

### Data Quality
Before cleaning and combining our datasets, we reviewed their overall quality to identify any issues that could affect our analysis. Since our five datasets came from different sources, we expected differences in formatting, how often the data was reported, geographic coverage, and data availability. We focused on four main areas of data quality: accuracy, completeness, timeliness, and consistency. We also checked the quality of our final integrated dataset.

#### Accuracy
To make sure our analysis was based on reliable data, we collected our datasets from reliable sources, including Zillow Research, the U.S. Census Bureau, the Bureau of Labor Statistics, and Freddie Mac. These organizations regularly collect and publish housing and economic data. However, using reliable sources does not mean that every value is completely accurate.

The Zillow Home Value Index provides estimates of typical home values rather than actual sale prices. Similarly, the median household income data from the ACS is based on survey responses rather than exact income information from every household.

We also looked at whether unusual values were caused by actual economic conditions or errors in the data. For example, the highest unemployment rate in our original dataset was 30.5% in Nevada in April 2020. Although this value was unusually high, it reflected the economic impact of the COVID-19 pandemic. We decided to keep this value because removing it would not accurately reflect that time.

For the household income dataset, our cleaning script treats income values of zero or less as missing to avoid including potentially incorrect values.

#### Completeness 
We checked the completeness of our datasets by looking for missing values, missing records, and gaps in state and year coverage. Most of our datasets had the information we needed for our selected time period.

The original Zillow dataset contains monthly home values for all 50 states and the District of Columbia. Between 2015 and 2024, we found one missing monthly home value in the original dataset. The cleaned Zillow dataset contains 500 annual records with no missing values or duplicate state-year combinations.

The original unemployment dataset contains 6,120 monthly records with no missing values or duplicates. The mortgage rate dataset contains 521 weekly records with no missing values or duplicate dates. The CPI dataset also contains all 120 expected monthly records from 2015 to 2024.

The main issue with completeness was in the median household income dataset. The U.S. Census Bureau did not release its standard ACS one-year estimates for 2020 because of difficulties collecting data during the COVID-19 pandemic. Instead of removing the entire year or estimating the missing values, we kept the 2020 records and left the income values blank. This allowed us to continue analyzing home values, unemployment rates, and mortgage rates across the full ten-year period.

#### Timeliness
Our project focuses on home values and economic conditions from 2015 to 2024. Some of our original datasets contain data outside of this time period, but we limited our analysis to these ten years to keep everything consistent.

We also considered how often each dataset was reported. Zillow home values, unemployment rates, and CPI were reported monthly, while mortgage rates were reported weekly. Household income was already reported annually. To make our datasets easier to compare, we calculated annual averages for the monthly and weekly data.

Using annual averages helped us see long-term trends across states, but we lost some details from the original data. For example, sudden changes in unemployment or mortgage rates throughout the year may not be fully captured in an annual average.

#### Consistency
Consistency was important because our datasets had different formats, column names, geographic identifiers, and data types.

The original Zillow dataset was in a wide format, while the other datasets had observations in separate rows. We reorganized the Zillow dataset so that each row represented a specific state and year.

We also made sure geographic identifiers were consistent so that records from different sources could be matched correctly. This included using the same state names and storing state FIPS codes as two-character strings to keep leading zeros. We also limited our integrated dataset to the 50 U.S. states, leaving out the District of Columbia and Puerto Rico.

Since mortgage rates and CPI were reported nationally, we matched these datasets by year instead of by state and year. Each state received the same national value for a given year. These steps helped us keep the structure consistent across all five datasets.

#### Post-Integration Data Quality Assessment
After combining our datasets, we ran additional quality checks in our [data integration script](scripts/03_integrate_data.py).

Our [final integrated dataset](data/integrated/integrated_housing_economic_2015_2024.csv) contains 500 records and 11 columns, covering all 50 states from 2015 to 2024. There are no duplicate state-year combinations or missing values in the home value, unemployment rate, or mortgage rate columns.

As expected, there are 50 missing household income values, all from 2020. This also led to 50 missing values in both the home value-to-income ratio and inflation-adjusted household income columns. These missing values were expected and were not the result of errors during integration.

We also used one-to-one and many-to-one join validation to make sure records were not accidentally duplicated when combining the datasets. The final dataset uses consistent geographic identifiers, annual records, and units of measurement. Monetary values were also adjusted to 2024 dollars to make comparisons across years easier.

To assess post-integration accuracy, we used join validation and checked for unexpected missing values. Although these checks cannot independently verify original data accuracy, they help identify integration errors.

For timeliness, every dataset in the integrated file covers the same 2015–2024 period at an annual level. The only gap is 2020 income, because the Census Bureau did not release its standard ACS 1-year estimates for that year.

These checks helped confirm that our datasets were combined correctly while maintaining coverage of all 50 states from 2015 to 2024. More details about our quality checks can be found in our [Integration and Data Quality Documentation](docs/integration_and_data_quality.md).

### Data Cleaning
After reviewing the quality of our datasets, we cleaned the data to address the issues we found. Since our datasets came from different sources, we needed to make their formats consistent before combining them. Our main cleaning steps included removing unnecessary columns, filtering records, changing data types, standardizing geographic identifiers, and calculating annual averages. We used Python and pandas for these steps, which are documented in our [data cleaning script](scripts/02_clean_data.py). We also kept the original and cleaned datasets separate to make it easier to track the changes we made throughout the process.

#### Zillow Home Value Index (ZHVI)
The original Zillow dataset contained several geographic identifier columns and monthly home values outside of our selected time period. We removed unnecessary columns and kept only the RegionName column and monthly home values from 2015 to 2024. This helped us keep only the information relevant to our project.

Since the original dataset was in a wide format, we used the pandas melt() function to convert it into a long format, where each row represented a state and month. We then extracted the year from each date and calculated the average home value for each state and year. We also removed the District of Columbia since our analysis focuses on the 50 U.S. states.

Lastly, we renamed the columns to make them easier to understand. After cleaning, the [cleaned Zillow dataset](data/cleaned/zillow_home_values_cleaned.csv) contained 500 records, with one record for each state and year. These changes helped make the dataset more consistent and easier to combine with our other datasets.

#### Median Household Income (ACS)
For the household income dataset, we renamed the original Census columns to make them easier to understand. For example, we renamed B19013_001E to median_household_income to better describe what the column represents.

We converted household income values to a numeric data type and treated any invalid values or values of zero or less as missing. This helped prevent incorrect values from affecting our analysis. We also removed extra spaces from state names and formatted state FIPS codes as two-character strings to keep leading zeros.

As mentioned in our data quality assessment, the standard ACS one-year estimates were unavailable for 2020. We decided to leave these values missing rather than estimate or replace them, since doing so could affect the accuracy of our results.

Since household income was already reported annually, we did not need to calculate annual averages. The [cleaned household income dataset](data/cleaned/census_income_cleaned.csv) was then ready to be combined with our other datasets using state FIPS codes and year.

#### State Unemployment Rates
The original unemployment dataset contained monthly data, which did not match the annual format needed for our analysis. To fix this, we converted the date column to a datetime format and made sure unemployment rates were stored as numeric values.

We then grouped the data by state FIPS code, state abbreviation, state name, and year to calculate the average annual unemployment rate for each state. We also rounded the rates to two decimal places.

We reviewed unusually high unemployment rates, especially those recorded during the COVID-19 pandemic. We decided to keep these values because they reflected actual economic conditions rather than errors in the data.

The [cleaned unemployment dataset](data/cleaned/state_unemployment_annual_2015_2024.csv) contains 510 annual records, including the District of Columbia, which was later removed when we combined the datasets.

#### 30-Year Fixed Mortgage Rates
The original mortgage rate dataset contained weekly records. We converted the dates to a datetime format and extracted the year and month from each date.

We then calculated monthly and annual average mortgage rates. For the annual dataset, we used the original weekly values instead of averaging the monthly averages. We also kept track of how many weekly records were used for each annual average and rounded the mortgage rates to three decimal places.

Since mortgage rates are reported nationally, the cleaned annual dataset contains one record per year. Calculating annual averages helped make the data consistent with our other datasets and allowed us to combine them by year.

We saved the cleaned data in two separate files: a [monthly mortgage rate dataset](data/cleaned/mortgage30us_monthly_2015_2024.csv) and an [annual mortgage rate dataset](data/cleaned/mortgage30us_annual_2015_2024.csv). 

#### Consumer Price Index (CPI)
The original CPI dataset contained monthly records. Like our other datasets, we converted the dates to a datetime format, extracted the year, and calculated annual average CPI values.

We also made sure each year had all 12 monthly records since missing months could affect the accuracy of the annual average and inflation adjustment.

We used 2024 as our base year and calculated an inflation adjustment factor by dividing the 2024 annual CPI by the annual CPI for each year. We later used this factor to convert home values and household incomes into 2024 dollars.

The [cleaned CPI dataset](data/cleaned/cpi_annual_2015_2024.csv) contains ten annual records, making it easier to compare home values and household incomes across different years while accounting for inflation.

#### Preparing the Datasets for Integration
After cleaning all five datasets, we checked the number of records, missing values, and duplicate identifiers. All of our cleaning steps were included in our Python script so that others could repeat the same process without manually editing the datasets.

By making geographic identifiers consistent, converting data into annual values, and handling missing or invalid values, we prepared our datasets to be combined. State-level datasets were matched by state identifiers and year, while national-level datasets were matched by year alone. These steps helped improve the quality and consistency of our data while keeping the information needed to answer our research questions.

### Findings
After cleaning and integrating our datasets, we developed a [final integrated dataset](data/integrated/integrated_housing_economic_2015_2024.csv) consisting of 500 observations representing all 50 U.S. states from 2015 to 2024. Using this dataset, we examined the relationships between housing values and economic conditions, focusing on household income, unemployment, and housing affordability. Our analysis results are available in the [analysis summary](outputs/analysis_summary.txt).

#### Changes in Home Values 
Our findings demonstrated a major increase in typical home values across the United States throughout the study period. The average typical home value across states increased from approximately $202,225 in 2015 to $365,651 in 2024. The median percentage increase across states was 82% in nominal dollars and 38% after adjusting for inflation. This difference demonstrates the importance of accounting for inflation when comparing housing values over time.

Idaho experienced the largest nominal increase in home values at 144%, followed by Florida at 119% and Utah at approximately 116%. In comparison, North Dakota and Louisiana experienced smaller increases of 18% and 20%, respectively. Both North Dakota and Louisiana experienced declines in inflation-adjusted home values. These findings demonstrate that housing market growth varied considerably across states.

![Annual average home value by state](outputs/figures/rq1_home_values_by_state.png)

#### Relationship Between Household Income and Home Values
Our analysis identified a strong positive relationship between median household income and typical home values. Across 450 observations with available income data, the Pearson correlation coefficient was 0.822. After adjusting for inflation, the correlation remained positive at 0.763.

These results suggest that states and years with higher median household incomes generally had higher home values. However, this relationship does not establish causation, as other economic and geographic factors may influence both variables.

![Household income and home values](outputs/figures/rq2_income_vs_home_value.png)

#### Relationship Between Unemployment and Home Values
Unlike household income, unemployment demonstrated a relatively weak relationship with home values. The overall correlation coefficient was -0.070, with a p-value of 0.120, indicating that the pooled relationship was not statistically significant at the 0.05 significance level.

However, when examining changes within individual states and excluding 2020, the correlation became more negative at -0.380. This demonstrates how different analytical approaches and unusual economic conditions can influence the interpretation of results.

![Unemployment and home values](outputs/figures/rq3_unemployment_vs_home_value.png)

#### Changes in Housing Affordability
To examine housing affordability, we calculated the ratio of typical home value to median household income. The average ratio across states increased from 3.54 in 2015 to 4.41 in 2024. Furthermore, 48 of the 50 states experienced an increase in this ratio, suggesting that housing values generally grew faster than household incomes.

Idaho experienced the largest increase in its ratio at 1.74, followed by Montana at 1.62 and Washington at 1.59. Louisiana and North Dakota were the only states that experienced decreases.

Although this ratio does not account for all housing-related expenses, it provides a useful indicator of how housing affordability has changed over time.

![Changes in housing affordability](outputs/figures/rq4_value_to_income_change.png)

Overall, our findings highlight major changes in housing values and affordability across the United States. By integrating multiple datasets, we were able to examine relationships that would not have been possible using housing data alone. Our findings also demonstrate the importance of consistent geographic identifiers and inflation adjustments when conducting comparative economic analysis. 

All numerical results and visualizations were generated using our [data analysis script](scripts/04_analyze.py), with additional numerical results available in our [output tables](outputs/tables/).

### Future Work 

#### Lessons Learned
Throughout this project, our group gained a better understanding of the importance of data quality, cleaning, integration, and reproducibility when working with multiple data sources. Although our initial goal was to examine the relationship between housing values and economic conditions, a significant portion of our project involved preparing the datasets before conducting our analysis. We learned that the reliability of our findings depends heavily on the quality of the underlying data.

One of our biggest takeaways was the importance of establishing a consistent structure across datasets. Since our datasets contained different reporting frequencies, geographic identifiers, and formats, we needed to make several cleaning decisions before integration. Establishing a consistent state-year structure allowed us to successfully combine information from five different datasets.

We also learned that missing values and unusual observations should not always be removed or replaced. For example, we decided to preserve the missing household income values for 2020 rather than introduce potentially inaccurate estimates. Similarly, unusually high unemployment rates during the COVID-19 pandemic represented actual economic conditions rather than errors in the data. These decisions helped us understand the importance of considering the context behind data quality issues.

#### Expanding Our Data Sources
In the future, we could incorporate additional datasets to better understand the factors that influence housing values. Some potential variables include population growth, housing supply, construction costs, property taxes, and migration patterns. These variables could help us better understand why certain states experienced larger increases in housing values than others.

Additionally, our current measure of housing affordability primarily focuses on the relationship between typical home values and median household income. Future work could incorporate estimated monthly mortgage payments, rental costs, and household expenses to develop a more comprehensive measure of affordability. Although our integrated dataset includes national mortgage rates, we could further explore how changes in interest rates affect the cost of purchasing a home.

#### Expanding Geographic and Temporal Coverage
Our current project focuses on annual observations across all 50 U.S. states between 2015 and 2024. One limitation of this approach is that state-level data may not accurately represent housing conditions within individual communities. Future work could examine housing values at the county or metropolitan level to better understand differences between urban, suburban, and rural areas.

We could also expand our analysis to include a longer time period or use monthly observations to examine shorter-term changes in economic conditions. However, expanding our geographic and temporal coverage would require additional data cleaning, quality assessments, and integration strategies to ensure that the datasets remain consistent and comparable.

#### Improving Analysis and Reproducibility
Another opportunity for future work would be to explore more advanced statistical methods. While our current analysis primarily examines trends, correlations, and affordability ratios, future research could use regression models to examine multiple economic variables simultaneously. This could help us better understand the relationships between housing values and different economic conditions while accounting for additional factors.

We could also continue improving the reproducibility of our project by expanding automated data quality checks, testing the workflow across different operating systems, and improving long-term access to the original datasets. These improvements would make it easier for future researchers to update our datasets, identify potential data quality issues, and reproduce our findings.

Overall, this project helped us recognize that data curation is an essential part of conducting reliable data analysis. By continuing to improve our data sources, cleaning methods, documentation, and analytical approaches, future work could provide a more comprehensive understanding of housing affordability and economic conditions across the United States.

### Challenges
Throughout our project, our group encountered several challenges related to data formatting, missing values, geographic consistency, data integration, and interpretation. Since our project involved combining five datasets from different sources, ensuring that the data was consistent and reliable was an important part of our workflow.

#### Differences in Data Structure and Reporting Frequency
One of our biggest challenges was that our datasets were organized differently and reported information at different frequencies. The Zillow dataset contained monthly home values in a wide format, while the household income dataset contained annual observations. Additionally, the unemployment and CPI datasets contained monthly observations, while the mortgage rate dataset contained weekly observations.

To address these differences, we transformed the Zillow dataset into a long format and calculated annual averages for datasets containing monthly and weekly observations. This allowed us to establish a consistent state-year structure for integration. However, using annual averages also meant losing some information about short-term economic changes.

#### Missing Household Income Data
Another significant challenge was the absence of standard ACS one-year household income estimates for 2020 due to the COVID-19 pandemic. This created a gap in our dataset and limited our ability to examine housing affordability throughout the entire study period.

Rather than estimating or replacing the missing values, we decided to preserve them. As a result, our household income and housing affordability analyses used 450 observations instead of the full 500. This decision helped us maintain the accuracy and transparency of our data without introducing potentially misleading estimates.

#### Geographic Consistency and Data Integration
Our datasets also differed in geographic coverage and identifiers. Some datasets included the District of Columbia and Puerto Rico, while our research focused specifically on the 50 U.S. states. We also needed to ensure that state names and FIPS codes were formatted consistently.

To address these issues, we standardized geographic identifiers and used the cleaned Zillow dataset as the foundation for integration. We implemented join validation and additional integrity checks in our [data integration script](scripts/03_integrate_data.py) to prevent duplicate records and identify unexpected missing values.

#### Unusual Economic Conditions
The COVID-19 pandemic introduced unusual economic conditions during our selected time period. For example, Nevada experienced an unemployment rate of 30.5% in April 2020. Although this value was unusually high, it reflected actual economic conditions rather than an error in the data.

This challenged us to distinguish between inaccurate data and legitimate extreme observations. We decided to retain these values and examine how excluding 2020 affected the relationship between unemployment and home values.

#### Data Accessibility and Reproducibility
Another challenge involved ensuring that our workflow could be reproduced by others. Since our datasets came from different organizations, we needed to consider their accessibility, licensing restrictions, and acquisition methods. Publicly available data does not necessarily mean that it can be freely redistributed.

We organized our workflow into separate scripts and maintained separate folders for raw, cleaned, and integrated datasets. This helped improve the organization and transparency of our project. However, ensuring continued access to the original datasets remains an important consideration for long-term reproducibility.

Overall, these challenges helped us understand that working with real-world data requires careful decision-making throughout the data curation process. Addressing these issues allowed us to develop an integrated dataset that supported our research questions while remaining transparent about its limitations.

### Reproducing
To support reproducibility for future work, our project is organized into separate scripts for data acquisition, cleaning, integration, and analysis. The following instructions describe how to reproduce our results using the existing project files provided. 

#### Step 1) Clone the Repository
Open a terminal and clone our GitHub repository using the following commands:

```bash
git clone https://github.com/beneemen/BBAK-project1-IS477.git
cd BBAK-project1-IS477
git checkout final-project
```

#### Step 2) Install Software Needs
Python 3.12 or later is required to execute our workflow. The necessary Python packages are listed in our [requirements.txt](requirements.txt) file.

Install the required packages by running:

```bash
pip install -r requirements.txt
```
For more precise reproducibility, [requirements-freeze.txt](requirements-freeze.txt) records the exact Python package versions used to test the workflow on macOS with Python 3.13.5.

To recreate the tested environment on macOS using Python 3.13.5, run:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-freeze.txt
```

While `requirements.txt` specifies the minimum package requirements, `requirements-freeze.txt` provides an exact record of the tested dependencies. Users on other operating systems may prefer to use `requirements.txt` for compatibility.

#### Step 3) Access all Datasets
The available original datasets are located in the [raw data folder](data/raw/). The [data acquisition script](scripts/01_collect_data.py) automatically verifies the integrity of the raw datasets against the [SHA-256 checksums](data/raw/checksums.sha256). If required files are missing, the script retrieves them from their original sources when possible.

A Census API key is only required when downloading Census data through the API. All five original datasets are currently available in the raw data folder, allowing users to reproduce the data cleaning, integration, and analysis processes without an API key.

#### Step 4) Execute Workflow

From the root directory of the repository, run:

```bash
python run_all.py
```

The [run_all.py](run_all.py) script automatically executes the following five steps in order:

1. [01_collect_data.py](scripts/01_collect_data.py): Verifies raw datasets using SHA-256 checksums and downloads missing files when possible.
2. [02_clean_data.py](scripts/02_clean_data.py): Cleans and standardizes the raw datasets.
3. [03_integrate_data.py](scripts/03_integrate_data.py): Combines the cleaned datasets and performs data quality checks.
4. [04_analyze.py](scripts/04_analyze.py): Conducts the analysis and generates tables and visualizations.
5. [05_assess_quality.py](scripts/05_assess_quality.py): Assesses the quality of the integrated dataset for accuracy, completeness, timeliness, and consistency. The workflow stops with an error if any check fails, and the results are saved in the [outputs directory](outputs/).

**Optional Commands**

| Command | Purpose |
| --- | --- |
| `python run_all.py --collect` | Re-downloads FRED datasets. |
| `python run_all.py --census` | Re-downloads Census data using an API key. |
| `python run_all.py --collect --census` | Re-downloads both FRED and Census datasets. |
| `python run_all.py --update-checksums` | Intentionally updates the stored SHA-256 checksums. |

These optional commands are not required to reproduce the original project results. Users should retain the original datasets and recorded checksums when reproducing the submitted release.

If newly downloaded data differs from the recorded versions, the workflow reports data drift and continues. Updated datasets may produce different analytical results. Subsequent runs may require restoring the original files or intentionally updating the expected checksums.

#### Step 5) Review Results
After executing the workflow, the generated results can be accessed in the following different locations:
- [Cleaned datasets](data/cleaned/)
- [Final integrated dataset](data/integrated/integrated_housing_economic_2015_2024.csv)
- [Numerical result tables](outputs/tables/)
- [Visualizations](outputs/figures/)
- [Analysis summary](outputs/analysis_summary.txt)

The final integrated dataset should contain 500 records and 11 columns, representing all 50 U.S. states from 2015 to 2024. There should be no duplicate state-year combinations, and the 50 missing household income values should correspond to 2020.

Additional explanations of our integration process, analytical methods, and findings are available in our [Integration and Analysis Notebook](notebooks/Integration_and_Analysis.ipynb).

By organizing our workflow into separate scripts and documenting the required steps, we hope and aim to make our project transparent, accessible, and reproducible for others.

### References

#### Data Sources + References 
- Zillow Research. (n.d.). *Zillow Home Value Index (ZHVI).* https://www.zillow.com/research/data/

- U.S. Census Bureau. (2015–2024). *American Community Survey 1-Year Estimates, Table B19013: Median Household Income in the Past 12 Months.* https://data.census.gov/

- U.S. Bureau of Labor Statistics. (n.d.). *State unemployment rates.* Federal Reserve Bank of St. Louis, FRED. https://fred.stlouisfed.org/

- Freddie Mac. (n.d.). *30-Year Fixed Rate Mortgage Average in the United States (MORTGAGE30US).* Federal Reserve Bank of St. Louis, FRED. https://fred.stlouisfed.org/series/MORTGAGE30US

- U.S. Bureau of Labor Statistics. (n.d.). *Consumer Price Index for All Urban Consumers: All Items in U.S. City Average (CPIAUCNS).* Federal Reserve Bank of St. Louis, FRED. https://fred.stlouisfed.org/series/CPIAUCNS

#### Software and Tools Used
- Python Software Foundation. (2025). *Python* (Version 3.13.5) [Computer software]. https://www.python.org/
- pandas Development Team. (2025). *pandas* (Version 2.3.3) [Computer software]. https://pandas.pydata.org/
- NumPy Developers. (2026). *NumPy* (Version 2.5.5) [Computer software]. https://numpy.org/
- SciPy Developers. (2026). *SciPy* (Version 1.18.1) [Computer software]. https://scipy.org/
- Matplotlib Development Team. (2026). *Matplotlib* (Version 3.11.2) [Computer software]. https://matplotlib.org/
- Project Jupyter. (2026). *Jupyter Notebook* (Version 7.6.6) [Computer software]. https://jupyter.org/
- Requests. (2026). *Requests: HTTP for Humans* (Version 2.34.2) [Computer software]. https://requests.readthedocs.io/
- GitHub. (n.d.). *GitHub.* https://github.com/

Additional information regarding software dependencies and data licensing can be found in the [requirements file](requirements.txt), [Data License](DATA_LICENSE.md), and [Software License](LICENSE).

#### Additional References 
- U.S. Geological Survey. (n.d.). *Science Data Lifecycle Model.* https://www.usgs.gov/data-management/data-lifecycle
