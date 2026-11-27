# Housing Prices and Economic Conditions in the United States (2015–2024)

IS 477 course project. We study how median household income, unemployment, and mortgage rates relate to typical home values across the 50 U.S. states from 2015 to 2024. Our results are associations, not causal effects.

**Team:** Krissy Ho, Amanda Dorado, BJ Mensah, Ben Liang

## Research questions
1. How have typical home values changed across U.S. states from 2015 to 2024?
2. What relationship exists between median household income and typical home values across states and years?
3. How are state unemployment rates associated with typical home values?
4. Which states experienced the largest changes in the ratio of typical home value to median household income?

## Quick start: reproduce the results

```bash
pip install -r requirements.txt      # Python 3.9+
python run_all.py                    # clean -> integrate -> analyze (about 10 seconds)
```

`run_all.py` runs the scripts in `scripts/` in order and stops with an error if any step fails (the integration step also stops if its data checks fail). It uses the raw files already stored in `data/raw/`, so no internet connection or API key is needed. When it finishes you will have:

| Output | Location |
|---|---|
| Cleaned datasets | `data/cleaned/` |
| Integrated dataset (500 rows: 50 states × 10 years) | `data/integrated/integrated_housing_economic_2015_2024.csv` |
| Result tables and a text summary | `outputs/tables/`, `outputs/analysis_summary.txt` |
| Figures | `outputs/figures/` |

For an explained, step-by-step version of the integration and analysis with interpretation of every result, open `notebooks/Integration_and_Analysis.ipynb` (run from the repo root or from `notebooks/`). It produces the same integrated dataset as the scripts.

## Workflow

| Step | Script | What it does |
|---|---|---|
| 1. Collect (optional) | `scripts/01_collect_data.py` | Re-downloads the raw FRED data (mortgage, CPI, state unemployment) and, with `--census` and a `CENSUS_API_KEY`, the Census income data. Run with `python run_all.py --collect`. Not needed to reproduce our results. |
| 2. Clean | `scripts/02_clean_data.py` | Cleans each raw dataset, prints its quality checks (rows, missing values, duplicate keys), and saves the result to `data/cleaned/`. |
| 3. Integrate | `scripts/03_integrate_data.py` | Joins the cleaned datasets by state and year, runs integrity checks, and saves `data/integrated/`. |
| 4. Analyze | `scripts/04_analyze.py` | Answers the four research questions and saves tables, figures, and a summary to `outputs/`. |

Shared file paths and constants are in `scripts/config.py`.

## Repository layout

```
run_all.py                 runs the whole workflow
requirements.txt
data/
  raw/                     files as downloaded (Zillow raw file is not stored, see below)
  cleaned/                 one cleaned file per dataset
  integrated/              final state-year dataset
scripts/                   01_collect, 02_clean, 03_integrate, 04_analyze, config
notebooks/
  Integration_and_Analysis.ipynb   explained version of steps 3-4
  original/                        the team's original exploration and cleaning notebooks, kept for provenance
outputs/                   tables, figures, analysis_summary.txt
docs/                      project plan, status reports, integration and data quality documentation
```

## Data sources

| Dataset | Source | Raw file | Used as |
|---|---|---|---|
| Zillow Home Value Index (ZHVI), monthly by state | [Zillow Research](https://www.zillow.com/research/data/) | `data/raw/zillow_home_values_raw.csv` (not stored) | `home_value` (annual average) |
| ACS 1-year median household income, table B19013 | [U.S. Census Bureau](https://data.census.gov/) via the Census API | `data/raw/census_income_raw.csv` | `median_household_income` |
| State unemployment rates (monthly, seasonally adjusted, series `<ST>UR`) | [FRED](https://fred.stlouisfed.org/) (BLS) | `data/raw/state_unemployment_monthly_2015_2024.csv` | `unemployment_rate` (annual average) |
| 30-Year Fixed Rate Mortgage Average (`MORTGAGE30US`, weekly) | [FRED](https://fred.stlouisfed.org/series/MORTGAGE30US) (Freddie Mac) | `data/raw/MORTGAGE30US.csv` | `mortgage_rate` (annual average, national) |
| CPI-U, all items, not seasonally adjusted (`CPIAUCNS`, monthly) | [FRED](https://fred.stlouisfed.org/series/CPIAUCNS) (BLS) | `data/raw/CPIAUCNS.csv` | converts dollars to 2024 dollars |

**Zillow raw file.** The raw Zillow download is not stored in the repository. If it is present at `data/raw/zillow_home_values_raw.csv`, step 2 regenerates the cleaned Zillow file from it. If it is missing, step 2 uses the committed `data/cleaned/zillow_home_values_cleaned.csv` and prints a notice. The raw file has one row per state and one column per month (a `RegionName` column plus date columns).

## Integration and data quality
See [`docs/integration_and_data_quality.md`](docs/integration_and_data_quality.md) for the data quality assessment of each dataset, the cleaning and integration steps, and the rationale for each decision. In brief:
- Zillow is the base table (50 states × 10 years). DC is removed in the Zillow cleaning step, and Puerto Rico is not in the Zillow state data, so both are excluded.
- The standard 2020 ACS 1-year estimates were not released, so income is missing for 2020. We keep those rows and leave income blank (no imputation).
- Monthly and weekly series are averaged to annual values. Mortgage rates and CPI are national and are joined on year only.
- Every join is validated as one-to-one (state-year) or many-to-one (year), and the integration script fails if any integrity check does not pass.

## Final report
Placeholder: the final written report will be added here.
