"""Run lightweight offline project checks and keep a local JSON run log."""

import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def check_environment() -> str:
    if sys.prefix == sys.base_prefix:
        raise ValueError("Use the virtual environment interpreter")
    import aquamind

    if aquamind.__version__ != version("aquamind-ai"):
        raise ValueError("Installed aquamind-ai version does not match imported package")
    count = 0
    for line in (ROOT / "requirements.lock").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, expected = line.split("==", 1)
        if version(name) != expected:
            raise ValueError(f"Installed version differs from lock: {name}")
        count += 1
    return f"Isolated environment; aquamind-ai {aquamind.__version__}; {count} locked versions match"


def check_configuration() -> str:
    from aquamind.config import load_config

    load_config(ROOT)
    return "MVP configuration loaded and validated"


def check_inputs() -> str:
    inventory = json.loads((ROOT / "docs/input_inventory.json").read_text(encoding="utf-8"))
    for item in inventory["files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f"Input changed: {item['path']}")
    return f"{len(inventory['files'])} input sizes and SHA-256 hashes unchanged"


def run_tests() -> str:
    result = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT,
                            capture_output=True, text=True, timeout=120)
    if result.returncode:
        raise ValueError(result.stdout + result.stderr)
    return result.stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tests", action="store_true", help="Also run pytest when code changes justify it")
    args = parser.parse_args()
    checks = [("environment", check_environment), ("configuration", check_configuration),
              ("input_integrity", check_inputs)]
    if args.tests:
        checks.append(("pytest", run_tests))
    started = datetime.now(timezone.utc)
    results = []
    for name, check in checks:
        try:
            detail = check()
            status = "PASS"
        except Exception as error:
            detail, status = str(error), "FAIL"
        results.append({"check": name, "status": status, "detail": detail})
        print(f"{status}: {name}: {detail}")
    report = {"started_at_utc": started.isoformat(), "tests_requested": args.tests,
              "status": "PASS" if all(r["status"] == "PASS" for r in results) else "FAIL",
              "checks": results}
    directory = ROOT / "artifacts/reports/checks"
    directory.mkdir(parents=True, exist_ok=True)
    destination = directory / (started.strftime("%Y%m%dT%H%M%S%fZ") + ".json")
    destination.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Log: {destination.relative_to(ROOT).as_posix()}")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
