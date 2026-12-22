"""Rebuild every local output from inputs/ on a fresh clone, offline, then run the tests.

Usage, after installing the locked environment:  python -X utf8 scripts/rebuild_all.py
Logs and timings go to artifacts/reports/rebuild/. Stops at the first failure.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
STEPS = [
    ("environment_and_inputs", ["scripts/verify_project.py"]),
    ("raw_copies", ["-m", "aquamind.data.prepare_raw"]),
    ("weather", ["-m", "aquamind.data.weather"]),
    ("dams", ["-m", "aquamind.data.dams"]),
    ("eda", ["-m", "aquamind.data.eda"]),
    ("spi", ["-m", "aquamind.features.spi"]),
    ("spi_validation", ["-m", "aquamind.features.spi_validation"]),
    ("release_report_times", ["scripts/restore_release_timestamps.py", "reports"]),
    ("drought", ["-m", "aquamind.features.drought"]),
    ("verify_spi", ["scripts/verify_spi_release.py"]),
    ("supervised", ["-m", "aquamind.features.supervised", "--retrospective"]),
    ("selection", ["-m", "aquamind.models.selection"]),
    ("evaluation", ["scripts/restore_release_timestamps.py", "evaluation"]),
    ("model_release", ["scripts/verify_model_release.py"]),
    ("demo_scenario", ["scripts/run_scenario.py"]),
    ("tests", ["-m", "pytest", "-q"]),
]


def main() -> int:
    logs = ROOT / "artifacts/reports/rebuild"
    logs.mkdir(parents=True, exist_ok=True)
    results = []
    for name, arguments in STEPS:
        started = time.monotonic()
        with (logs / f"{name}.log").open("wb") as log:
            code = subprocess.run([sys.executable, "-X", "utf8", *arguments], cwd=ROOT,
                                  stdout=log, stderr=subprocess.STDOUT).returncode
        seconds = round(time.monotonic() - started, 1)
        results.append(dict(step=name, status="PASS" if code == 0 else "FAIL", seconds=seconds))
        print(f"{results[-1]['status']} {name} ({seconds} s)", flush=True)
        if code:
            print(f"See artifacts/reports/rebuild/{name}.log")
            break
    summary = dict(finished_at_utc=datetime.now(timezone.utc).isoformat(), steps=results)
    (logs / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return 0 if all(r["status"] == "PASS" for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
