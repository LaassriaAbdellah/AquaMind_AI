"""Verify M03 packaging without fitting or reopening supervised train/test CSVs."""

import hashlib
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

from aquamind.config import PROJECT_ROOT
from aquamind.models.inference import export_forecast, load_model, package_model


def verify(root: Path = PROJECT_ROOT) -> dict:
    original = pd.read_csv
    reads = []

    def guarded(path, *args, **kwargs):
        relative = Path(path).relative_to(root).as_posix()
        if Path(relative).name in {"supervised_test.csv", "supervised_train.csv", "supervised_monthly.csv"}:
            raise AssertionError("Train/test parsing forbidden during release")
        reads.append(relative)
        return original(path, *args, **kwargs)

    protected = ["docs/m03_02_selection.json", "docs/m03_03_test_result.json",
                 "data/processed/supervised_test.csv", "artifacts/reports/spi3/calibration.json",
                 "artifacts/reports/final_evaluation/evaluation_receipt.json",
                 "artifacts/reports/final_evaluation/test_predictions.csv"]
    hashes = {p: hashlib.sha256((root / p).read_bytes()).hexdigest() for p in protected}
    frozen = json.loads((root / "docs/m02_freeze_manifest.json").read_text(encoding="utf-8"))["release"]
    result = json.loads((root / "docs/m03_03_test_result.json").read_text(encoding="utf-8"))
    assert hashes["data/processed/supervised_test.csv"] == result["receipt"]["identity"]["test_sha256"]
    assert hashes["artifacts/reports/spi3/calibration.json"] == frozen["files"]["artifacts/reports/spi3/calibration.json"]["sha256"]
    assert json.loads((root / "artifacts/reports/final_evaluation/evaluation_receipt.json").read_text(encoding="utf-8")) == result["receipt"]
    with patch.object(Ridge, "fit", side_effect=AssertionError("Fit forbidden")), \
            patch.object(StandardScaler, "fit", side_effect=AssertionError("Fit forbidden")), \
            patch.object(pd, "read_csv", guarded):
        packaging = package_model(root)
        export = export_forecast(root)
        assert load_model(root / "artifacts/models/frozen_model.json") == load_model(root / "configs/frozen_model.json")
        # Export correctness only: no new test predictions or metrics computed.
        forecast = pd.read_csv(root / "data/processed/forecast.csv", keep_default_na=False)
        cache = pd.read_csv(root / "artifacts/reports/final_evaluation/test_predictions.csv")
        cached = cache.loc[cache.model_id.eq("ridge_alpha_1")]
        assert np.array_equal(forecast.spi3_pred.to_numpy(), cached.predicted_spi3.to_numpy())
        assert forecast.target_month.tolist() == cached.target_month.tolist()
        assert forecast.issue_date.eq("").all() and forecast.horizon_months.eq(1).all()
    assert all(hashlib.sha256((root / p).read_bytes()).hexdigest() == h for p, h in hashes.items())
    code_files = ["src/aquamind/features/supervised.py", "src/aquamind/models/selection.py",
                  "src/aquamind/models/evaluation.py", "src/aquamind/models/inference.py",
                  "configs/training.json", "configs/evaluation.json", "configs/frozen_model.json",
                  "scripts/verify_model_release.py", "tests/test_inference.py"]
    code_hashes = {p: hashlib.sha256((root / p).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in code_files}
    report = dict(status="PASS", packaging=packaging, export=export, csv_reads=reads,
                  fit_guard_passed=True, archived_predictions_copied_exactly=True,
                  protected_files_unchanged=hashes, text_lf_sha256=code_hashes)
    (root / "docs/m03_04_release.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
