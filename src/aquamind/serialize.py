"""JSON records shared by the API and the database loader."""

import json

import pandas as pd

CELL_COLUMNS = ["grid_id", "month", "rain_mm", "rain_3m_mm", "spi3", "quality_flag",
                "calibration_id"]


def records(frame: pd.DataFrame) -> list[dict]:
    """Missing values become null, never zero."""
    return json.loads(frame.to_json(orient="records"))
