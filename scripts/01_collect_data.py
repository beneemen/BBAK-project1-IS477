"""STEP 1: get the raw data into data/raw and check it against SHA-256 checksums.

    python scripts/01_collect_data.py                     # check the raw files (downloads any that are missing)
    python scripts/01_collect_data.py --collect           # re-download the FRED data and compare it to the checksums
    python scripts/01_collect_data.py --census            # re-download Census income (needs CENSUS_API_KEY)
    python scripts/01_collect_data.py --collect --census  # re-download both
    python scripts/01_collect_data.py --update-checksums  # save the current files' hashes as the new expected values

The expected hashes are stored in data/raw/checksums.sha256 (same format as `shasum -a 256`).
FRED and the Census Bureau do not publish checksums, so we record our own and check every file against them.

  - A stored file that does not match its checksum stops the workflow (the file was changed or damaged).
  - A freshly downloaded file that does not match is reported as UPDATED/DRIFT (the provider revised its data)
    and the workflow continues with the new file.

Zillow cannot be downloaded automatically (the file URL changes); see the README.
"""
import argparse, hashlib, io, os, urllib.request
import pandas as pd
from config import *

CHECKSUMS = RAW / "checksums.sha256"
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

ZILLOW_HELP = (f"Zillow must be downloaded by hand: open https://www.zillow.com/research/data/, download the state-level "
               f"Zillow Home Value Index (ZHVI) file, and save it as {ZILLOW_RAW.relative_to(ROOT)}")


# ---------- downloads ----------

def fred_csv(sid):
    """Download one FRED series (2015-2024) as CSV bytes, exactly as FRED serves it."""
    with urllib.request.urlopen(FRED.format(sid=sid), timeout=60) as response:
        return response.read()


def collect_mortgage():
    MORTGAGE_RAW.write_bytes(fred_csv("MORTGAGE30US"))


def collect_cpi():
    CPI_RAW.write_bytes(fred_csv("CPIAUCNS"))


def collect_unemployment():
    """Monthly, seasonally adjusted unemployment rate for each state (FRED series <ST>UR), combined into one file."""
    frames = []
    for abbr, (name, fips) in STATES.items():
        df = pd.read_csv(io.BytesIO(fred_csv(f"{abbr}UR"))); df.columns = ["date", "unemployment_rate"]
        df["date"] = pd.to_datetime(df["date"]); df["year"] = df["date"].dt.year
        df["unemployment_rate"] = pd.to_numeric(df["unemployment_rate"], errors="coerce")
        df["state_fips"], df["state_abbr"], df["state_name"] = fips, abbr, name
        frames.append(df)
    out = pd.concat(frames, ignore_index=True)[["state_fips", "state_abbr", "state_name", "date", "year", "unemployment_rate"]]
    out.to_csv(UNEMP_RAW, index=False, lineterminator="\n")


def collect_census():
    """ACS 1-year median household income (B19013) by state. 2020 standard 1-year estimates were not released."""
    import requests
    key = os.environ.get("CENSUS_API_KEY")
    if not key:
        raise RuntimeError("set the CENSUS_API_KEY environment variable (free key: https://api.census.gov/data/key_signup.html)")
    frames = []
    for year in list(range(START_YEAR, 2020)) + list(range(2021, END_YEAR + 1)):
        r = requests.get(f"https://api.census.gov/data/{year}/acs/acs1",
                         params={"get": "NAME,B19013_001E", "for": "state:*", "key": key}, timeout=30)
        r.raise_for_status(); data = r.json()
        df = pd.DataFrame(data[1:], columns=data[0]); df["year"] = year; frames.append(df)
    pd.concat(frames, ignore_index=True).to_csv(CENSUS_RAW, index=False, lineterminator="\n")


# raw file -> function that downloads it (None = must be downloaded by hand)
SOURCES = {
    ZILLOW_RAW: None,
    CENSUS_RAW: collect_census,
    UNEMP_RAW: collect_unemployment,
    MORTGAGE_RAW: collect_mortgage,
    CPI_RAW: collect_cpi,
}


# ---------- checksums ----------

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_checksums():
    """Read data/raw/checksums.sha256 into {file name: hash}."""
    expected = {}
    for line in CHECKSUMS.read_text().splitlines():
        if line.strip():
            digest, name = line.split(maxsplit=1)
            expected[name.strip().lstrip("*")] = digest.lower()
    return expected


def write_checksums():
    lines = [f"{sha256(p)}  {p.name}" for p in sorted(SOURCES, key=lambda p: p.name) if p.exists()]
    CHECKSUMS.write_text("\n".join(lines) + "\n")
    print(f"Saved {len(lines)} checksums to {CHECKSUMS.relative_to(ROOT)}")


# ---------- main ----------

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Get the raw data and check it against SHA-256 checksums.")
    ap.add_argument("--collect", "--redownload", action="store_true", help="re-download the FRED data (needs internet)")
    ap.add_argument("--census", action="store_true", help="re-download Census income (needs CENSUS_API_KEY)")
    ap.add_argument("--update-checksums", action="store_true", help="save the current files' hashes as the new expected values")
    args = ap.parse_args(); ensure_dirs()

    if not CHECKSUMS.exists() and not args.update_checksums:
        raise SystemExit(f"Missing {CHECKSUMS.relative_to(ROOT)}. Run with --update-checksums to create it.")
    expected = read_checksums() if CHECKSUMS.exists() else {}
    problems, drifted = [], []
    print("Checking raw data against", CHECKSUMS.relative_to(ROOT))

    for path, download in SOURCES.items():
        name, downloaded = path.name, False
        wanted = args.census if download is collect_census else args.collect
        refresh = download is not None and wanted

        if refresh or not path.exists():
            if download is None:                          # Zillow: manual download only
                if ZILLOW_CLEAN.exists():
                    print(f"  MISSING        {name}: {ZILLOW_HELP}.")
                    print(f"                 The cleaning step will use the committed {ZILLOW_CLEAN.name} instead.")
                else:
                    problems.append(f"{name} is missing. {ZILLOW_HELP}.")
                continue
            print(f"  downloading    {name} ...")
            try:
                download(); downloaded = True
            except Exception as e:
                if not path.exists():
                    problems.append(f"{name} is missing and could not be downloaded: {e}")
                    continue
                print(f"  WARNING        could not download {name} ({e}); checking the stored file instead")

        actual = sha256(path)
        if name not in expected:
            print(f"  NEW            {name}  sha256={actual}  (no expected checksum yet)")
            if not downloaded and not args.update_checksums:
                problems.append(f"{name} has no expected checksum. Run with --update-checksums to record one.")
        elif actual == expected[name]:
            print(f"  MATCH          {name}")
        elif downloaded:                                  # provider revised its data: report it and keep going
            drifted.append(name)
            print(f"  UPDATED/DRIFT  {name}: the downloaded file differs from the recorded version")
            print(f"                 expected sha256={expected[name]}")
            print(f"                 new      sha256={actual}")
        else:                                             # a stored file changed: stop
            print(f"  MISMATCH       {name}")
            if not args.update_checksums:
                problems.append(f"{name} does not match its checksum (expected {expected[name]}, got {actual}). "
                                f"Restore it with `git checkout -- {path.relative_to(ROOT)}` or re-download it with --collect.")

    if args.update_checksums:
        write_checksums()
    elif drifted:
        print(f"\n{len(drifted)} file(s) changed at the source; the rest of the workflow will use the new data.")
        print("To keep the new data as the baseline, run again with --update-checksums.")
        print("To go back to the committed data, run `git checkout -- data/raw`.")

    if problems:
        raise SystemExit("\nRaw data check failed:\n  - " + "\n  - ".join(problems))
    print("Raw data is ready in", RAW.relative_to(ROOT))
