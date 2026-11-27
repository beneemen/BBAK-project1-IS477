"""STEP 1 (optional): download the raw data into data/raw.

The repository already contains the raw files (except Zillow), so this step is only needed to
refresh the data. It needs internet access. Usage:

    python scripts/01_collect_data.py                 # mortgage, CPI, unemployment (no key needed)
    python scripts/01_collect_data.py --census        # also Census income (needs CENSUS_API_KEY)

Zillow cannot be downloaded automatically (the file URL changes); see the README.
"""
import argparse, os, sys
import pandas as pd
from config import *

FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}&cosd=%d-01-01&coed=%d-12-31" % (START_YEAR, END_YEAR)

STATES = {  # abbreviation -> (name, 2-character FIPS code); 50 states + DC
    "AL": ("Alabama", "01"), "AK": ("Alaska", "02"), "AZ": ("Arizona", "04"), "AR": ("Arkansas", "05"),
    "CA": ("California", "06"), "CO": ("Colorado", "08"), "CT": ("Connecticut", "09"), "DE": ("Delaware", "10"),
    "DC": ("District of Columbia", "11"), "FL": ("Florida", "12"), "GA": ("Georgia", "13"), "HI": ("Hawaii", "15"),
    "ID": ("Idaho", "16"), "IL": ("Illinois", "17"), "IN": ("Indiana", "18"), "IA": ("Iowa", "19"),
    "KS": ("Kansas", "20"), "KY": ("Kentucky", "21"), "LA": ("Louisiana", "22"), "ME": ("Maine", "23"),
    "MD": ("Maryland", "24"), "MA": ("Massachusetts", "25"), "MI": ("Michigan", "26"), "MN": ("Minnesota", "27"),
    "MS": ("Mississippi", "28"), "MO": ("Missouri", "29"), "MT": ("Montana", "30"), "NE": ("Nebraska", "31"),
    "NV": ("Nevada", "32"), "NH": ("New Hampshire", "33"), "NJ": ("New Jersey", "34"), "NM": ("New Mexico", "35"),
    "NY": ("New York", "36"), "NC": ("North Carolina", "37"), "ND": ("North Dakota", "38"), "OH": ("Ohio", "39"),
    "OK": ("Oklahoma", "40"), "OR": ("Oregon", "41"), "PA": ("Pennsylvania", "42"), "RI": ("Rhode Island", "44"),
    "SC": ("South Carolina", "45"), "SD": ("South Dakota", "46"), "TN": ("Tennessee", "47"), "TX": ("Texas", "48"),
    "UT": ("Utah", "49"), "VT": ("Vermont", "50"), "VA": ("Virginia", "51"), "WA": ("Washington", "53"),
    "WV": ("West Virginia", "54"), "WI": ("Wisconsin", "55"), "WY": ("Wyoming", "56"),
}


def fred_series(sid):
    return pd.read_csv(FRED.format(sid=sid))


def collect_mortgage():
    fred_series("MORTGAGE30US").to_csv(MORTGAGE_RAW, index=False); print("saved", MORTGAGE_RAW.name)


def collect_cpi():
    fred_series("CPIAUCNS").to_csv(CPI_RAW, index=False); print("saved", CPI_RAW.name)


def collect_unemployment():
    """Monthly, seasonally adjusted unemployment rate for each state (FRED series <ST>UR)."""
    frames = []
    for abbr, (name, fips) in STATES.items():
        df = fred_series(f"{abbr}UR"); df.columns = ["date", "unemployment_rate"]
        df["date"] = pd.to_datetime(df["date"]); df["year"] = df["date"].dt.year
        df["unemployment_rate"] = pd.to_numeric(df["unemployment_rate"], errors="coerce")
        df["state_fips"], df["state_abbr"], df["state_name"] = fips, abbr, name
        frames.append(df)
    out = pd.concat(frames, ignore_index=True)[["state_fips", "state_abbr", "state_name", "date", "year", "unemployment_rate"]]
    out.to_csv(UNEMP_RAW, index=False); print("saved", UNEMP_RAW.name, len(out), "rows")


def collect_census():
    """ACS 1-year median household income (B19013) by state. 2020 standard 1-year estimates were not released."""
    import requests
    key = os.environ.get("CENSUS_API_KEY")
    if not key:
        sys.exit("Set the CENSUS_API_KEY environment variable (free key: https://api.census.gov/data/key_signup.html)")
    frames = []
    for year in list(range(START_YEAR, 2020)) + list(range(2021, END_YEAR + 1)):
        r = requests.get(f"https://api.census.gov/data/{year}/acs/acs1",
                         params={"get": "NAME,B19013_001E", "for": "state:*", "key": key}, timeout=30)
        r.raise_for_status(); data = r.json()
        df = pd.DataFrame(data[1:], columns=data[0]); df["year"] = year; frames.append(df)
        print(f"downloaded {year}: {len(df)} rows")
    pd.concat(frames, ignore_index=True).to_csv(CENSUS_RAW, index=False); print("saved", CENSUS_RAW.name)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--census", action="store_true", help="also download Census income (needs API key)")
    args = ap.parse_args(); ensure_dirs()
    collect_mortgage(); collect_cpi(); collect_unemployment()
    if args.census: collect_census()
    print("Zillow: download manually into data/raw/zillow_home_values_raw.csv (see README).")
