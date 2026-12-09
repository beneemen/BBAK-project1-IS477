### Contributions by project partner:

## Amanda: 

My initial contributions focused on data documentation and the acquisition and cleaning of U.S. Census household income data. I helped develop the data dictionary and metadata documentation and contributed to several sections of the README including Data Profile, Data Quality, Data Cleaning, Findings, Future Work, Challenges, Reproducing, and References. Toward the end of the project, I focused on improving reproducibility, verifying the workflow in a separate environment, and reviewing the repository to ensure it met the final project requirements.

## Ben: 

Initially cleaned mortgage rate data. When datasets were ready for use, then integrated and analyzed all of them. After integration and analysis, reorganized the repository to be cleaner, follow more functional structure and added the scripts to run each step. Provided a run all script with options to run as is or to optionally re-collect data. Then, wrote parts of the readme in terms of introduction, research questions, workflow, repository layout, data sources, and details on integration and data quality.

## BJ:

Initially, I collected and cleaned the FRED state unemployment data for all 50 states and DC, converting monthly rates into annual averages for integration, and wrote my sections of the status report. Toward the end of the project, I added SHA-256 integrity checks to the data collection step so the workflow verifies every raw file before cleaning, flags changes in newly downloaded source data, and runs from acquisition through analysis with `run_all.py`. I also recorded the exact package versions in `requirements-freeze.txt`, tested the full workflow on a fresh copy of the repository, and reviewed the repository for licensing and documentation issues.

## Krissy:
Initially, I focused on collecting and cleaning the Zillow Home Value Index (ZHVI) dataset. This involved removing unnecessary columns, filtering the data to our selected time period, and converting monthly home values into annual averages. Toward the end of the project, I worked on writing and organizing several sections of the README, including the summary, data profile, data quality, and data cleaning sections. I also researched data licensing requirements and created the licensing documentation. 
