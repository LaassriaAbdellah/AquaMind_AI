"""Essential offline M02 closure checks and an explicit, non-overwriting freeze."""

import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pandas as pd

from aquamind.config import load_config
from aquamind.features.drought import build_drought_monthly, read_drought_monthly
from aquamind.features.spi import fit_spi3, transform_spi3


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "docs/m02_freeze_manifest.json"
REPORTS = ROOT / "artifacts/reports/spi3/release"
TESTS = [
    "tests/test_spi.py::test_trailing_three_month_sum_calendar_gaps_and_incomplete_rain",
    "tests/test_spi.py::test_known_gamma_exponential_zero_mass_and_normal_transform",
    "tests/test_drought.py::test_missing_propagation_review_windows_and_unchanged_scores",
]
CODE_FILES = ["src/aquamind/features/spi.py", "src/aquamind/features/spi_validation.py",
              "src/aquamind/features/drought.py", "src/aquamind/config.py", "configs/project.toml",
              "requirements.txt", "requirements.lock", "scripts/verify_spi_release.py",
              "tests/test_spi.py", "tests/test_spi_validation.py", "tests/test_drought.py"]


def fingerprint(relative: str, mode: str = "bytes") -> dict:
    data = (ROOT / relative).read_bytes()
    if mode == "text_lf":
        data = data.replace(b"\r\n", b"\n")
    elif mode == "json_without_generation_time":
        value = json.loads(data)
        value.pop("generated_at_utc", None)
        data = json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode("utf-8")
    return dict(sha256=hashlib.sha256(data).hexdigest(), mode=mode)


def check_release() -> dict:
    config = load_config(ROOT)
    metadata = json.loads((ROOT / "data/processed/drought_monthly.metadata.json").read_text(encoding="utf-8"))
    calibration_path = ROOT / metadata["inputs"]["calibration"]["path"]
    calibration_bytes = calibration_path.read_bytes()
    calibration = json.loads(calibration_bytes)
    for item in metadata["inputs"].values():
        if fingerprint(item["path"])["sha256"] != item["sha256"]:
            raise ValueError(f"Input hash differs from M02-03: {item['path']}")
    if fingerprint(metadata["file"])["sha256"] != metadata["csv_sha256"]:
        raise ValueError("CSV hash differs from M02-03 metadata")
    if (calibration["reference_start"], calibration["reference_end"]) != ("1981-01-01", "2010-12-01"):
        raise ValueError("Reference is not 1981-2010")
    monthly = pd.read_csv(ROOT / metadata["inputs"]["climate_monthly"]["path"])
    diagnostics = pd.read_csv(ROOT / metadata["inputs"]["diagnostics"]["path"])
    output = read_drought_monthly(ROOT / metadata["file"])
    regenerated = build_drought_monthly(monthly, calibration, diagnostics, tuple(metadata["reviewed_rain_dates"]))
    regenerated["dataset_version"] = metadata["dataset_version"]
    pd.testing.assert_frame_equal(output, regenerated, check_dtype=False)
    regenerated_hash = hashlib.sha256(regenerated.to_csv(index=False, lineterminator="\n").encode("utf-8")).hexdigest()
    if regenerated_hash != metadata["csv_sha256"]:
        raise ValueError("In-memory regeneration did not reproduce exact CSV bytes")
    assert len(output) == 528 and output.spi3.notna().sum() == 526
    assert not output.duplicated(["grid_id", "month"]).any()
    assert output.month.tolist() == pd.date_range("1981-01-01", "2024-12-01", freq="MS").strftime("%Y-%m-%d").tolist()
    missing = output.spi3.isna()
    assert output.loc[missing, "month"].tolist() == ["1981-01-01", "1981-02-01"]
    assert output.loc[missing, ["spi_class", "is_drought", "rain_3m_mm"]].isna().all().all()
    assert output.loc[missing, "quality_flag"].eq("missing").all()
    assert np.isfinite(output.loc[~missing, "spi3"]).all()
    assert output.loc[~missing, "rain_3m_valid_months"].eq(3).all()
    # Independent arithmetic identity on the actual complete monthly input.
    np.testing.assert_allclose(output.rain_3m_mm, monthly.rain_mm.rolling(3, min_periods=3).sum(), rtol=0, atol=1e-10, equal_nan=True)
    assert output.loc[~missing, "is_drought"].eq(output.loc[~missing, "spi3"].le(-1)).all()

    # SCÉNARIO FICTIF: adversarial future values only in memory, never exported.
    altered = monthly.copy(deep=True)
    altered.loc[altered.month.gt("2010-12-01"), "rain_mm"] = 1e9
    assert fit_spi3(altered) == calibration
    cutoff = "2021-12-01"
    changed = monthly.copy(deep=True)
    changed.loc[changed.month.gt(cutoff), "rain_mm"] = 1e9
    historical = transform_spi3(monthly.loc[monthly.month.le(cutoff)], calibration)
    appended = transform_spi3(changed, calibration)
    pd.testing.assert_frame_equal(historical, appended.loc[appended.month.le(cutoff)].reset_index(drop=True))
    assert calibration_path.read_bytes() == calibration_bytes

    finite_alert = output.calibration_warning & ~missing
    confirm = output.independent_confirmation_required
    suspect = output.quality_flag.eq("suspect")
    assert suspect.eq(finite_alert | confirm | (output.cdf_clipped & ~missing)).all()
    assert not output.cdf_clipped.any()
    partition = dict(calibration_only=int((finite_alert & ~confirm).sum()),
                     confirmation_only=int((confirm & ~finite_alert).sum()),
                     both=int((finite_alert & confirm).sum()))
    assert partition == {"calibration_only": 84, "confirmation_only": 32, "both": 3}
    assert int(suspect.sum()) == 119 and int(confirm.sum()) == 35
    assert output.loc[output.month.eq("1995-01-01"), "spi3"].iloc[0] == -2.940830246756002
    assert output.loc[output.month.eq("2023-08-01"), "spi3"].iloc[0] == 5.320032905874615
    review = output.loc[suspect, ["month", "spi3", "spi_class", "quality_notes", "calibration_warning",
                                  "independent_confirmation_required", "extreme_spi", "outside_reference_range",
                                  "reviewed_event_in_window"]].copy()
    review["review_group"] = np.where(review.calibration_warning & review.independent_confirmation_required, "both",
                                      np.where(review.calibration_warning, "calibration_only", "confirmation_only"))
    REPORTS.mkdir(parents=True, exist_ok=True)
    review.to_csv(REPORTS / "quality_review.csv", index=False)
    artifact_files = [metadata["file"], "artifacts/reports/spi3/implementation_values.csv",
                      "artifacts/reports/spi3/implementation_summary.json"]
    artifact_files += [item["path"] for item in metadata["inputs"].values()]
    files = {name: fingerprint(name) for name in artifact_files}
    files["data/processed/drought_monthly.metadata.json"] = fingerprint("data/processed/drought_monthly.metadata.json", "json_without_generation_time")
    files.update({name: fingerprint(name, "text_lf") for name in CODE_FILES})
    return dict(dataset_version=metadata["dataset_version"], calibration_id=calibration["calibration_id"],
                csv_sha256=metadata["csv_sha256"], files=files,
                runtime={name: version(name) for name in ("numpy", "pandas", "scipy")},
                rows=len(output), finite_spi=int((~missing).sum()), quality_partition=partition,
                calibration_warning_total=int(output.calibration_warning.sum()),
                finite_calibration_warning=int(finite_alert.sum()), confirmation_count=int(confirm.sum()),
                overlap_months=output.loc[finite_alert & confirm, "month"].tolist(),
                review_criteria_counts={name: int(output[name].sum()) for name in ("extreme_spi", "outside_reference_range", "reviewed_event_in_window")},
                checks=["input/calibration integrity", "exact CSV regeneration without writing dataset",
                        "actual monthly rolling identity", "missing values and nullable outcomes",
                        "reference fit invariant to altered post-2010 rain",
                        "historical scores invariant to altered future after 2021-12",
                        "119/35 review partition and unchanged extremes"],
                ml_handoff={"target": "SPI-3(t+1)", "reference": "1981-2010 frozen; reference scores retrospective",
                            "splits_by_target_month": {name: {k: str(v) for k, v in bounds.items()} for name, bounds in config["splits"].items()},
                            "observed_columns_available_only_at_or_before_issue_month": ["rain_mm", "rain_3m_mm", "spi3"],
                            "review_columns": metadata["metadata_only_columns"],
                            "restriction": "No review-based automatic filtering or predictive features; availability/lagging and supervised splits are M03 work, not implemented here"})


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tests", action="store_true", help="Run only the four essential selected pytest cases")
    parser.add_argument("--freeze", action="store_true", help="Create manifest once; requires --tests; never replace a different freeze")
    args = parser.parse_args()
    report = dict(started_at_utc=datetime.now(timezone.utc).isoformat(), status="FAIL")
    try:
        if args.freeze and not args.tests:
            raise ValueError("Initial freeze requires --tests to archive current evidence")
        release = check_release()
        report["checks"] = release
        if args.tests:
            command = [sys.executable, "-m", "pytest", "-q", *TESTS]
            result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=90)
            report["pytest"] = dict(command=["python", "-m", "pytest", "-q", *TESTS], returncode=result.returncode,
                                     stdout=result.stdout, stderr=result.stderr)
            if result.returncode:
                raise ValueError("Selected pytest cases failed")
        if MANIFEST.exists():
            frozen = json.loads(MANIFEST.read_text(encoding="utf-8"))
            if frozen["release"] != release:
                raise ValueError("Freeze differs: review changes explicitly; existing manifest left untouched")
        elif args.freeze:
            frozen = dict(release_id="M02-SPI3-v1", frozen_at_utc=report["started_at_utc"], release=release,
                          pytest_evidence=report["pytest"], scope="Technical GO with scientific reservations; not user approval or GitHub publication")
            MANIFEST.write_text(json.dumps(frozen, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
        else:
            raise ValueError("No freeze manifest; use --freeze --tests for initial closure")
        report["status"] = "PASS"
    except Exception as error:
        report["error"] = f"{type(error).__name__}: {error}"
    REPORTS.mkdir(parents=True, exist_ok=True)
    destination = REPORTS / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + ".json")
    destination.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "log": destination.relative_to(ROOT).as_posix(),
                      "error": report.get("error"), "quality_partition": report.get("checks", {}).get("quality_partition"),
                      "pytest": report.get("pytest", {}).get("stdout", "not rerun")}, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
