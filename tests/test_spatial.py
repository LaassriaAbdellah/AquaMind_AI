"""Fictional data only."""

import numpy as np
import pandas as pd

from aquamind.features.supervised import FEATURES, TARGET
from aquamind.geospatial import spatial


def test_month_with_missing_day_stays_missing():
    daily = pd.DataFrame({"grid_id": "g", "date": ["20000101", "20000102", "20000201"],
                          "rain_mm": [1.0, np.nan, 2.0]})
    result = spatial.monthly_rain(daily)
    assert np.isnan(result["rain_mm"].iloc[0]) and result["rain_mm"].iloc[1] == 2.0


def fictional_rows(seed):
    rng = np.random.default_rng(seed)
    months = pd.date_range("2011-01-01", periods=48, freq="MS").strftime("%Y-%m-%d")
    rows = pd.DataFrame(rng.normal(size=(48, len(FEATURES))), columns=FEATURES)
    rows[TARGET] = rng.normal(size=48)
    rows["target_month"] = months
    rows["split"] = ["train"] * 36 + ["test"] * 12
    return rows


def test_held_out_cell_does_not_train_its_own_model():
    rows = {name: fictional_rows(i) for i, name in enumerate("abc")}
    before = spatial.evaluate(rows, "b")
    rows["a"].loc[rows["a"]["split"] == "train", TARGET] += 100
    after = spatial.evaluate(rows, "b")

    def pick(frame, method):
        chosen = frame[(frame.grid_id == "a") & (frame.method == method)]
        return chosen["predicted_spi3"].to_numpy()

    assert np.allclose(pick(before, "leave_one_cell_out"), pick(after, "leave_one_cell_out"))
    assert not np.allclose(pick(before, "local_train"), pick(after, "local_train"))
