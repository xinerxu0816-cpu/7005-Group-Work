"""Prepare a separate local copy for running the four notebooks. Python 3.10+."""

from pathlib import Path
import csv
import hashlib
import shutil
import tempfile

ROOT = Path(__file__).resolve().parent
CLEANING = "Xu_Xiner-Data-Cleaning"
RQ1 = "Liu_Yichen-RQ1"
RQ2 = "Wang_Yajie-RQ2"
RQ3 = "Tian_Yiming-RQ3"


def main():
    # Use the four source checksums distributed with the field analysis.
    with (ROOT / RQ2 / "checks/input_files.csv").open(encoding="utf-8-sig", newline="") as f:
        inputs = list(csv.DictReader(f))
    for row in inputs:
        source = ROOT / RQ2 / "input" / row["file"]
        if hashlib.sha256(source.read_bytes()).hexdigest() != row["sha256"]:
            raise SystemExit(f"Input checksum mismatch: {source.name}. Check the source file.")
    work = ROOT / "local_run"
    if work.exists():
        raise SystemExit("local_run already exists. Open it in JupyterLab or rename it before making a fresh copy.")
    # Finish all file operations in a temporary directory before exposing the copy.
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        stage = Path(tmp) / "local_run"
        for name in (CLEANING, RQ1, RQ2, RQ3):
            shutil.copytree(ROOT / name, stage / name,
                            ignore=shutil.ignore_patterns(".DS_Store", ".ipynb_checkpoints", "__pycache__"))
        raw = stage / CLEANING / "data/input"
        raw.mkdir(exist_ok=True, parents=True)
        for row in inputs:
            if row["source"] == "openalex":
                shutil.copy2(stage / RQ2 / "input" / row["file"], raw / row["file"])
        # RQ1 expects both CSV files one directory below its notebook.
        rq1_input = stage / RQ1 / "input"
        rq1_input.mkdir(exist_ok=True)
        for filename in ("country.csv", "flows.csv"):
            shutil.copy2(stage / RQ1 / filename, rq1_input / filename)
        stage.rename(work)
    print("Verified the four source files and prepared local_run.")
    print("Next: python -m jupyterlab local_run")


if __name__ == "__main__":
    main()
