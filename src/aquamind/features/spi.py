"""SPI-3 with frozen reference-only Gamma calibration and explicit zero mass."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
from pandas.api.types import is_numeric_dtype, is_bool_dtype, is_complex_dtype
import scipy
from scipy.stats import gamma, norm

from aquamind.config import PROJECT_ROOT, load_config, project_path


ALGORITHM_VERSION = "spi3-gamma-mle-v1"
EPSILON = 1e-10


def accumulate_rainfall(monthly: pd.DataFrame) -> pd.DataFrame:
    """Make a complete single-grid monthly calendar and trailing 3-month sums."""
    required = {"grid_id", "month", "rain_mm"}
    if not required.issubset(monthly.columns) or not monthly.columns.is_unique or monthly.empty:
        raise ValueError("SPI input needs unique columns grid_id/month/rain_mm and nonempty rows")
    if monthly["grid_id"].isna().any() or monthly["grid_id"].nunique() != 1:
        raise ValueError("SPI MVP expects exactly one grid_id")
    grid = monthly["grid_id"].iloc[0]
    if not isinstance(grid, str) or not grid.strip():
        raise ValueError("SPI grid_id must be a nonempty string")
    dates = pd.to_datetime(monthly["month"], format="%Y-%m-%d", errors="coerce")
    if dates.isna().any() or not dates.dt.is_month_start.all() or not monthly["month"].astype(str).str.fullmatch(r"\d{4}-\d{2}-01").all():
        raise ValueError("SPI months must be ISO first-of-month dates")
    if dates.duplicated().any():
        raise ValueError("SPI input contains duplicate months")
    values = monthly["rain_mm"]
    if not is_numeric_dtype(values) or is_bool_dtype(values) or is_complex_dtype(values):
        raise ValueError("SPI rain_mm must be real numeric, with null for missing")
    if ((values.dropna() < 0).any() or not np.isfinite(values.dropna().to_numpy(dtype=float)).all()):
        raise ValueError("SPI rain_mm cannot be negative or infinite")
    rain = pd.Series(values.to_numpy(dtype=float, na_value=np.nan), index=pd.DatetimeIndex(dates)).sort_index()
    # Only rainfall coverage matters; missing temperature does not invalidate SPI.
    valid = pd.Series(True, index=monthly.index)
    if "rain_coverage" in monthly:
        valid &= monthly["rain_coverage"].eq(1.0)
    if "rain_quality_flag" in monthly:
        valid &= monthly["rain_quality_flag"].eq("ok")
    invalid_dates = dates.loc[~valid]
    rain.loc[invalid_dates] = np.nan
    rain = rain.reindex(pd.date_range(rain.index.min(), rain.index.max(), freq="MS"))
    result = pd.DataFrame({"grid_id": grid, "month": rain.index.strftime("%Y-%m-%d"),
                           "rain_mm": rain.to_numpy(),
                           "rain_3m_mm": rain.rolling(window=3, min_periods=3).sum().to_numpy()})
    return result


def fit_spi3(monthly: pd.DataFrame, reference_start: str = "1981-01-01",
             reference_end: str = "2010-12-01", min_valid: int = 20, min_positive: int = 10) -> dict:
    """Fit 12 reference distributions, never looking at post-reference samples."""
    if not (2 <= min_positive <= min_valid) or min_valid < 3:
        raise ValueError("Invalid minimum calibration counts")
    start, end = pd.Timestamp(reference_start), pd.Timestamp(reference_end)
    if start.day != 1 or end.day != 1 or start > end:
        raise ValueError("Reference bounds must be ordered month starts")
    # Restrict before rolling so no pre/post-reference observation enters fitting.
    dates = pd.to_datetime(monthly["month"], errors="coerce")
    reference = monthly.loc[dates.between(start, end)].copy()
    if reference.empty:
        raise ValueError("No monthly rainfall in the reference period")
    accumulated = accumulate_rainfall(reference)
    fit_dates = pd.to_datetime(accumulated["month"])
    parameters = {}
    for month in range(1, 13):
        values = accumulated.loc[fit_dates.dt.month.eq(month), "rain_3m_mm"].dropna().to_numpy()
        positive = values[values > 0]
        n, n_positive = len(values), len(positive)
        zero_count = int(np.count_nonzero(values == 0))
        entry = dict(n_valid=n, n_positive=n_positive, n_zero=zero_count,
                     zero_probability=zero_count / n if n else None,
                     shape=None, scale=None, loc=0.0, status="insufficient_reference")
        if n >= min_valid:
            if n_positive == 0:
                entry["status"] = "all_zero_reference"
            elif n_positive < min_positive:
                entry["status"] = "insufficient_positive_reference"
            elif np.ptp(positive) <= 1e-12 * max(1.0, float(positive.mean())):
                entry["status"] = "constant_positive_reference"
            else:
                try:
                    with warnings.catch_warnings():
                        warnings.simplefilter("error", RuntimeWarning)
                        shape, _, scale = gamma.fit(positive, floc=0, method="MLE")
                    if not np.isfinite([shape, scale]).all() or shape <= 0 or scale <= 0:
                        raise ValueError("Invalid Gamma parameters")
                    entry.update(shape=float(shape), scale=float(scale), status="ok")
                except (ValueError, RuntimeError, RuntimeWarning, FloatingPointError) as error:
                    entry.update(status="fit_failed", error=type(error).__name__)
        parameters[str(month)] = entry
    payload = dict(algorithm_version=ALGORITHM_VERSION, scipy_version=scipy.__version__,
                   reference_data_sha256=hashlib.sha256(accumulated.to_csv(index=False).encode("utf-8")).hexdigest(),
                   grid_id=accumulated["grid_id"].iloc[0], window_months=3,
                   reference_start=start.strftime("%Y-%m-%d"), reference_end=end.strftime("%Y-%m-%d"),
                   min_valid=min_valid, min_positive=min_positive, epsilon=EPSILON,
                   zero_convention="H(0)=q; H(x)=q+(1-q)*GammaCDF(x) for x>0",
                   fit_method="MLE on positive reference accumulations; loc fixed to zero",
                   parameters=parameters)
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True, allow_nan=False).encode()).hexdigest()[:16]
    return dict(payload, calibration_id=f"{ALGORITHM_VERSION}-{digest}")


def transform_spi3(monthly: pd.DataFrame, calibration: dict) -> pd.DataFrame:
    """Apply saved parameters without refitting; future rows cannot alter history."""
    accumulated = accumulate_rainfall(monthly)
    if accumulated["grid_id"].iloc[0] != calibration["grid_id"]:
        raise ValueError("Calibration grid_id does not match input")
    if calibration["algorithm_version"] != ALGORITHM_VERSION or calibration["window_months"] != 3:
        raise ValueError("Unsupported calibration algorithm")
    epsilon = calibration["epsilon"]
    if not 0 < epsilon < .5:
        raise ValueError("Invalid CDF clipping epsilon")
    result = accumulated.copy()
    result["spi3"] = np.nan
    result["quality_flag"] = "missing"
    result["quality_notes"] = "incomplete_three_month_window"
    result["cdf_clipped"] = False
    for month in range(1, 13):
        index = pd.to_datetime(result["month"]).dt.month.eq(month) & result["rain_3m_mm"].notna()
        entry = calibration["parameters"][str(month)]
        if entry["status"] != "ok":
            result.loc[index, "quality_flag"] = "suspect"
            result.loc[index, "quality_notes"] = "calibration:" + entry["status"]
            continue
        values = result.loc[index, "rain_3m_mm"]
        q = entry["zero_probability"]
        if not 0 <= q <= 1 or not np.isfinite([entry["shape"], entry["scale"]]).all() or min(entry["shape"], entry["scale"]) <= 0:
            raise ValueError("Invalid saved Gamma parameters or zero probability")
        cdf = q + (1 - q) * gamma.cdf(values, a=entry["shape"], loc=0, scale=entry["scale"])
        clipped = (cdf < epsilon) | (cdf > 1 - epsilon)
        scores = norm.ppf(np.clip(cdf, epsilon, 1 - epsilon))
        if not np.isfinite(scores).all():
            raise ValueError("SPI transform produced nonfinite scores")
        result.loc[index, "spi3"] = scores
        result.loc[index, "cdf_clipped"] = clipped
        result.loc[index, "quality_flag"] = np.where(clipped, "suspect", "ok")
        result.loc[index, "quality_notes"] = np.where(clipped, "numerical_cdf_clipping", "")
    result["calibration_id"] = calibration["calibration_id"]
    return result


def run_spi3_implementation(root: Path = PROJECT_ROOT) -> dict:
    """Save calibration and implementation evidence, not the M02-03 business table."""
    config = load_config(root)
    path = project_path(config, "climate_monthly", root, "outputs")
    evidence = json.loads((project_path(config, "reports", root) / "eda/summary.json").read_text(encoding="utf-8"))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != evidence["monthly_sha256"]:
        raise ValueError("Monthly input differs from the validated M01 EDA export")
    monthly = pd.read_csv(path)
    calibration = fit_spi3(monthly, str(config["spi"]["reference_start"]), str(config["spi"]["reference_end"]))
    output = transform_spi3(monthly, calibration)
    folder = project_path(config, "reports", root) / "spi3"
    folder.mkdir(parents=True, exist_ok=True)
    saved = folder / "calibration.json"
    saved.write_text(json.dumps(calibration, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    reloaded = json.loads(saved.read_text(encoding="utf-8"))
    pd.testing.assert_frame_equal(output, transform_spi3(monthly, reloaded))
    # A calculation trace for implementation review, not the final drought table/classes.
    output.to_csv(folder / "implementation_values.csv", index=False)
    missing = output.loc[output["spi3"].isna(), "month"].tolist()
    summary = dict(generated_at_utc=datetime.now(timezone.utc).isoformat(), input_sha256=digest,
                   calibration_id=calibration["calibration_id"], months=len(output),
                   finite_spi_count=int(np.isfinite(output["spi3"]).sum()), missing_months=missing,
                   calibration_statuses={month: p["status"] for month, p in calibration["parameters"].items()},
                   clipped_count=int(output["cdf_clipped"].sum()),
                   spi_min=float(output["spi3"].min()) if output["spi3"].notna().any() else None,
                   spi_max=float(output["spi3"].max()) if output["spi3"].notna().any() else None,
                   stage="M02-01 implementation checks only; climatology validation pending M02-02")
    (folder / "implementation_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(json.dumps(run_spi3_implementation(), ensure_ascii=False, indent=2))
