"""V07-03: SPI-3 per cell and the MVP model checked across cells.

Run: python -m aquamind.geospatial.spatial
"""

import json

import pandas as pd

from aquamind.config import load_config
from aquamind.features.spi import fit_spi3, transform_spi3
from aquamind.features.supervised import (FEATURES, TARGET, build_supervised, calendar_input,
                                          fit_rain_reference)
from aquamind.geospatial.climate import PREPARED, zones
from aquamind.geospatial.zones import ROOT
from aquamind.models.evaluation import diagnostic_scores
from aquamind.models.selection import (fit_monthly_climatology, make_ridge, persistence,
                                       predict_climatology)

PROTOCOL = ROOT / "configs" / "v07_evaluation.json"
DROUGHT = ROOT / "data" / "processed" / "drought_grid_monthly.csv"
FORECAST = ROOT / "data" / "processed" / "forecast_grid.csv"
REPORT = ROOT / "docs" / "v07_03_results.json"


def monthly_rain(daily):
    """Monthly totals; a month with any missing day stays missing."""
    frame = daily.assign(month=daily["date"].str[:7] + "-01")
    grouped = frame.groupby(["grid_id", "month"])["rain_mm"]
    result = grouped.sum().where(grouped.count() == grouped.size())
    return result.reset_index()


def cell_tables(monthly, splits, reference_start="1981-01-01", reference_end="2010-12-01"):
    """Own SPI calibration and supervised rows for one cell."""
    calibration = fit_spi3(monthly, reference_start, reference_end)
    drought = transform_spi3(monthly, calibration)
    reference = fit_rain_reference(calendar_input(drought), reference_start, reference_end)
    rows = build_supervised(drought, reference, splits)
    return drought, rows[rows["eligible"]]


def fit(train):
    return make_ridge(1.0).fit(train[FEATURES], train[TARGET])


def evaluate(rows_by_cell, mvp_id):
    """Predict each cell's test months; a held-out cell never trains its own model."""
    train = {g: r[r["split"] == "train"] for g, r in rows_by_cell.items()}
    mvp_model = fit(train[mvp_id])
    predictions = []
    for grid_id, rows in rows_by_cell.items():
        test = rows[rows["split"] == "test"]
        others = pd.concat([t for g, t in train.items() if g != grid_id])
        forecasts = {
            "persistence": persistence(test),
            "monthly_train_climatology":
                predict_climatology(test, fit_monthly_climatology(train[grid_id])),
            "local_train": fit(train[grid_id]).predict(test[FEATURES]),
            "leave_one_cell_out": fit(others).predict(test[FEATURES]),
            "mvp_cell_model": mvp_model.predict(test[FEATURES]),
        }
        for method, values in forecasts.items():
            predictions.append(pd.DataFrame({
                "grid_id": grid_id, "target_month": test["target_month"].to_numpy(),
                "method": method, "observed_spi3": test[TARGET].to_numpy(),
                "predicted_spi3": values}))
    return pd.concat(predictions, ignore_index=True)


def main():
    splits = load_config()["splits"]
    monthly = monthly_rain(pd.read_csv(PREPARED, dtype={"date": str}))
    mvp_id = next(z["grid_id"] for z in zones() if z["contains_mvp_point"])
    drought, rows = [], {}
    for grid_id, part in monthly.groupby("grid_id"):
        table, rows[grid_id] = cell_tables(part.reset_index(drop=True), splits)
        drought.append(table)
    pd.concat(drought).to_csv(DROUGHT, index=False, lineterminator="\n")
    predictions = evaluate(rows, mvp_id)
    predictions.to_csv(FORECAST, index=False, lineterminator="\n")
    scores = [{"grid_id": g, "method": m,
               **diagnostic_scores(p["observed_spi3"], p["predicted_spi3"])}
              for (g, m), p in predictions.groupby(["grid_id", "method"])]
    table = pd.DataFrame(scores)
    summary = {m: {"mae_mean": float(p["mae"].mean()), "mae_min": float(p["mae"].min()),
                   "mae_max": float(p["mae"].max()), "drought_detected": int(p["tp"].sum()),
                   "drought_months": int(p["drought_n"].sum())}
               for m, p in table.groupby("method")}
    report = {"protocol": json.loads(PROTOCOL.read_text(encoding="utf-8")), "mvp_cell": mvp_id,
              "summary": summary, "cells": scores}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for method, values in summary.items():
        print(method, {k: round(v, 3) for k, v in values.items()})
    print(table.pivot(index="grid_id", columns="method", values="mae").round(3).to_string())


if __name__ == "__main__":
    main()
