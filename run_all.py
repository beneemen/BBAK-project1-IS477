"""Run the whole workflow, in order, from the repository root:

    python run_all.py              # clean -> integrate -> analyze  (uses the raw files stored in data/raw)
    python run_all.py --collect    # also re-download raw data first (needs internet; see README)
"""
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
steps = [("clean the raw data", "02_clean_data.py"), ("integrate the datasets", "03_integrate_data.py"), ("run the analysis", "04_analyze.py")]
if "--collect" in sys.argv:
    steps.insert(0, ("collect the raw data", "01_collect_data.py"))

for i, (label, script) in enumerate(steps, 1):
    print(f"\n=== Step {i}/{len(steps)}: {label} ({script}) ===")
    result = subprocess.run([sys.executable, str(ROOT / "scripts" / script)], cwd=ROOT)
    if result.returncode != 0:
        sys.exit(f"\nStopped: {script} failed.")
print("\nDone. Integrated data: data/integrated/   Tables: outputs/tables/   Figures: outputs/figures/")
