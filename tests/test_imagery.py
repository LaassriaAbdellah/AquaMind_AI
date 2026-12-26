"""V08: arithmetic, masking and screen checks on fictional values."""

from datetime import date

import numpy as np
import pytest

from aquamind.dashboard import views
from aquamind.geospatial import imagery
from aquamind.scenarios.crop import crop_water_need
from test_dashboard import open_page

indices = pytest.importorskip("aquamind.geospatial.indices")
HYPOTHESES = dict(period_start=date(2000, 1, 1), period_end=date(2000, 1, 31), et0_mm=100.0,
                  kc=0.8, effective_rain_mm=30.0, area_ha=2.0, efficiency=0.5)


def test_index_is_undefined_for_a_zero_denominator():
    result = indices.normalized_difference([3.0, 0.0], [1.0, 0.0])
    assert result[0] == 0.5 and np.isnan(result[1])


def test_clouds_shadows_and_empty_pixels_are_masked():
    scl = np.array([3, 4, 6, 9])
    band = np.array([0.2, 0.2, 0.0, 0.2])
    assert indices.valid_mask(scl, [band]).tolist() == [False, True, False, False]


def test_water_area_units_and_largest_body():
    index = np.full((5, 5), -1.0)
    index[0, :3] = 1
    index[4, 4] = 1
    assert indices.water_area(index, np.ones((5, 5), bool)) == (0.0004, 0.0003)


def test_bounds_snap_to_the_20_m_grid():
    assert imagery.snapped_bounds((11, 39, 41, 61)) == (0, 20, 60, 80)


def test_crop_arithmetic():
    result = crop_water_need(**HYPOTHESES)
    assert result["etc_mm"] == 80 and result["net_need_mm"] == 50
    assert result["gross_volume_m3"] == 50 * 2 * 10 / 0.5
    assert crop_water_need(**{**HYPOTHESES, "effective_rain_mm": 500.0})["net_need_mm"] == 0


@pytest.mark.parametrize("change", [
    {"efficiency": 0.0}, {"efficiency": 1.2}, {"area_ha": -1.0}, {"kc": float("nan")},
    {"period_end": date(1999, 1, 1)}])
def test_crop_rejects_bad_hypotheses(change):
    with pytest.raises(ValueError):
        crop_water_need(**{**HYPOTHESES, **change})


def test_screen_reports_missing_information():
    app = open_page(views.PAGES[7])
    assert app.title[0].value == "Satellite et cultures"
    app.button[0].click().run()
    assert any("manquantes" in item.value for item in app.info)


@pytest.mark.parametrize("crs, accepted", [("EPSG:32629", True), ("EPSG:32630", False)])
def test_bands_must_share_crs_and_grid(tmp_path, monkeypatch, crs, accepted):
    rasterio = pytest.importorskip("rasterio")
    from rasterio.transform import from_origin

    folder = tmp_path / "fictional"
    folder.mkdir()
    for band in ("green", "red", "nir", "swir16", "scl"):
        size = 20 if band in ("swir16", "scl") else 10
        side = 40 // size
        with rasterio.open(folder / f"{band}.tif", "w", driver="GTiff", width=side, height=side,
                           count=1, dtype="uint16", crs=crs if band == "scl" else "EPSG:32629",
                           transform=from_origin(500000, 3500000, size, size)) as output:
            output.write(np.ones((side, side), "uint16"), 1)
    monkeypatch.setattr(indices, "CLIPS", tmp_path)
    if accepted:
        assert indices.read_scene("fictional")[0]["scl"].shape == (4, 4)
    else:
        with pytest.raises(ValueError):
            indices.read_scene("fictional")
