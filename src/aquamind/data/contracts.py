"""First prepared-data contract; no source conversion or imputation."""

from datetime import date

import numpy as np
import pandas as pd
from pandas.api.types import is_bool_dtype, is_numeric_dtype, is_complex_dtype


CLIMATE_COLUMNS = (
    "grid_id", "date", "rain_mm", "temp_c", "source_id", "quality_flag",
)
QUALITY_FLAGS = {"ok", "missing", "suspect"}


def validate_climate_daily(frame: pd.DataFrame) -> None:
    """Check schema, ISO dates and keys; preserve values and flag anomalies."""
    if not frame.columns.is_unique:
        raise ValueError("climate_daily: duplicate column names")
    missing = set(CLIMATE_COLUMNS) - set(frame.columns)
    if missing:
        raise ValueError(f"climate_daily: missing columns {sorted(missing)}")
    for name in ("grid_id", "source_id", "quality_flag"):
        if not frame[name].map(lambda value: isinstance(value, str) and bool(value.strip())).all():
            raise ValueError(f"climate_daily.{name}: expected nonempty strings")
    for value in frame["date"]:
        try:
            if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
                raise ValueError
        except (ValueError, TypeError):
            raise ValueError("climate_daily.date: expected YYYY-MM-DD") from None
    if frame.duplicated(["grid_id", "date"]).any():
        raise ValueError("climate_daily: duplicate grid_id/date")
    if not frame["quality_flag"].isin(QUALITY_FLAGS).all():
        raise ValueError("climate_daily.quality_flag: expected ok, missing or suspect")
    for name in ("rain_mm", "temp_c"):
        values = frame[name]
        if not is_numeric_dtype(values) or is_bool_dtype(values) or is_complex_dtype(values):
            raise ValueError(f"climate_daily.{name}: expected real numeric dtype, no coercion")
        if not np.isfinite(values.dropna().to_numpy(dtype=float)).all():
            raise ValueError(f"climate_daily.{name}: infinite values are invalid")
        if (values == -999).any():
            raise ValueError(f"climate_daily.{name}: convert missing sentinel to null upstream")
    missing_values = frame[["rain_mm", "temp_c"]].isna().any(axis=1)
    suspect_values = frame["rain_mm"] < 0
    if (missing_values & (frame["quality_flag"] != "missing")).any():
        raise ValueError("climate_daily: missing measurements must be flagged missing")
    if (suspect_values & ~frame["quality_flag"].isin(["suspect", "missing"])).any():
        raise ValueError("climate_daily: negative rain must be flagged suspect")
