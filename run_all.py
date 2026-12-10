"""Run the whole workflow, in order, from the repository root:

    python run_all.py                      # check raw data (SHA-256) -> clean -> integrate -> analyze -> assess quality
    python run_all.py --collect            # re-download the FRED data first and compare it to the checksums (needs internet)
    python run_all.py --collect --census   # also re-download Census income (needs CENSUS_API_KEY)
    python run_all.py --update-checksums   # save the current raw files' hashes as the new expected values

Options are passed to step 1 (scripts/01_collect_data.py); see that file and the README for details.
"""
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
steps = [("get and check the raw data", "01_collect_data.py"), ("clean the raw data", "02_clean_data.py"),
         ("integrate the datasets", "03_integrate_data.py"), ("run the analysis", "04_analyze.py"),
         ("assess the quality of the integrated data", "05_assess_quality.py")]

for i, (label, script) in enumerate(steps, 1):
    print(f"\n=== Step {i}/{len(steps)}: {label} ({script}) ===", flush=True)
    options = sys.argv[1:] if script == "01_collect_data.py" else []
    result = subprocess.run([sys.executable, str(ROOT / "scripts" / script), *options], cwd=ROOT)
    if result.returncode != 0:
        sys.exit(f"\nStopped: {script} failed.")
print("\nDone. Integrated data: data/integrated/   Tables: outputs/tables/   Figures: outputs/figures/   Quality report: outputs/data_quality_assessment.txt")
