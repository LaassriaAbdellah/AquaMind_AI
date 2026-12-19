"""SCENARIO FICTIF fixtures: inference invariants, never training/test metrics."""

import copy
import json

import numpy as np
import pandas as pd
import pytest

from aquamind.features.supervised import FEATURES
from aquamind.models.inference import fingerprint, load_model, predict


def example():
    model = dict(schema="linear-spi3-v1", features=FEATURES, alpha=1,
                 reference=["1981-01-01", "2010-12-01"], grid_id="fictional_grid",
                 mean=[1.] * 10, scale=[2.] * 10, coefficients=[0.1] * 10, intercept=-1.)
    model["model_version"] = "ridge-spi3-v1-" + fingerprint(model)[:16]
    frame = pd.DataFrame([{**dict.fromkeys(FEATURES, 3.), "grid_id": "fictional_grid",
                           "feature_month": "2020-01-01", "feature_max_date": "2020-01-31",
                           "nominal_issue_date": "2020-01-31", "actual_issue_date": "",
                           "target_month": "2020-02-01"}])
    return frame, model


def test_json_roundtrip_and_explicit_feature_order(tmp_path):
    frame, model = example()
    path = tmp_path / "model.json"
    path.write_text(json.dumps(model), encoding="utf-8")
    loaded = load_model(path)
    frame["target_spi3"] = 99999
    assert predict(frame, loaded)[0] == pytest.approx(0.)
    assert np.array_equal(predict(frame, loaded), predict(frame[frame.columns[::-1]], loaded))


def test_unavailable_and_invalid_features_fail():
    frame, model = example()
    for value in (np.nan, np.inf, -np.inf, "3", True):
        invalid = frame.copy()
        invalid[FEATURES[0]] = value
        with pytest.raises(ValueError):
            predict(invalid, model)
    with pytest.raises(ValueError):
        predict(frame.drop(columns=FEATURES[0]), model)
    with pytest.raises(ValueError):
        predict(frame.iloc[:0], model)


def test_chronology_horizon_grid_and_unknown_availability():
    frame, model = example()
    for key, value in [("target_month", "2020-03-01"), ("feature_max_date", "2020-02-01"),
                       ("feature_month", "2020-01-02"), ("nominal_issue_date", "2020-02-02"),
                       ("actual_issue_date", "2020-01-31"), ("grid_id", "another_grid")]:
        invalid = frame.copy()
        invalid[key] = value
        with pytest.raises(ValueError):
            predict(invalid, model)
    with pytest.raises(ValueError):
        predict(pd.concat([frame, frame]), model)


def test_model_tampering_and_invalid_scale_fail(tmp_path):
    _, model = example()
    path = tmp_path / "model.json"
    for reseal in (False, True):
        bad = copy.deepcopy(model)
        bad["scale"][0] = 0
        if reseal:
            bad.pop("model_version")
            bad["model_version"] = "ridge-spi3-v1-" + fingerprint(bad)[:16]
        path.write_text(json.dumps(bad), encoding="utf-8")
        with pytest.raises(ValueError):
            load_model(path)


def test_no_clipping_or_parameter_mutation():
    frame, model = example()
    before = copy.deepcopy(model)
    frame[FEATURES] = 1000.
    assert predict(frame, model)[0] > 5.32
    assert model == before
