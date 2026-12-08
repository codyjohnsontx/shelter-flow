"""Download the raw Austin CSVs. Run: uv run python -m shelter_flow.download"""

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

RAW = Path("data/raw")
URL = "https://data.austintexas.gov/api/views/{}/rows.csv?accessType=DOWNLOAD"
DATASETS = {
    "intakes": "wter-evkm",
    "outcomes": "9t4d-g238",
    "new_intakes": "pyqf-r2dc",
    "new_outcomes": "gsvs-ypi7",
}


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for name, dataset_id in DATASETS.items():
        path = RAW / f"{name}.csv"
        # curl uses the computer's own security certificates; --fail stops on an error page.
        subprocess.run(["curl", "--fail", "--silent", "--show-error", "--output", path,
                        URL.format(dataset_id)], check=True)
        manifest[name] = {
            "dataset": dataset_id,
            "rows": len(pd.read_csv(path, dtype=str)),
            "downloaded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
        print(name, manifest[name])
    (RAW / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
