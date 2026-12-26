"""V08-02: quality mask, NDVI, NDWI, MNDWI and water area on the downloaded clips.

Run: python -m aquamind.geospatial.indices
A water area is never converted into a volume.
"""

import json

import numpy as np
from scipy import ndimage

from aquamind.config import PROJECT_ROOT
from aquamind.geospatial.imagery import CLIPS, CONFIG, MANIFEST

OUTPUT = PROJECT_ROOT / "data" / "processed" / "imagery"
RESULTS = PROJECT_ROOT / "docs" / "v08_02_results.json"
# SCL: 0 no data, 1 defective, 3 cloud shadow, 8-9 cloud, 10 cirrus, 11 snow
INVALID_SCL = (0, 1, 3, 8, 9, 10, 11)
SCALE = 0.0001  # the distributor already removed the processing offset (see manifest)
PIXEL_KM2 = 10 * 10 / 1e6


def normalized_difference(a, b):
    """(a - b) / (a + b); undefined (NaN) where the denominator is zero."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    total = a + b
    return np.divide(a - b, total, out=np.full(total.shape, np.nan), where=total != 0)


def valid_mask(scl, bands):
    valid = ~np.isin(scl, INVALID_SCL)
    for band in bands:
        valid &= np.isfinite(band) & (band > 0)
    return valid


def water_area(index, valid):
    """Area of all water pixels and of the largest connected water body."""
    water = valid & (index > 0)
    labels, count = ndimage.label(water, structure=np.ones((3, 3)))
    largest = int(np.bincount(labels.ravel())[1:].max()) if count else 0
    return round(float(water.sum()) * PIXEL_KM2, 4), round(largest * PIXEL_KM2, 4)


def read_scene(scene):
    """Bands on the common 10 m grid; refuses clips that do not line up."""
    import rasterio

    arrays, grids = {}, {}
    for band in ("green", "red", "nir", "swir16", "scl"):
        with rasterio.open(CLIPS / scene / f"{band}.tif") as source:
            arrays[band] = source.read(1)
            grids[band] = (source.crs.to_string(), source.transform.c, source.transform.f,
                           source.transform.a, source.width, source.height)
    crs, west, north, _, width, height = grids["green"]
    for band, (other, x, y, size, w, h) in grids.items():
        factor = round(size / 10)
        if other != crs or (x, y) != (west, north) or (w * factor, h * factor) != (width, height):
            raise ValueError(f"{scene}: band {band} is not aligned with the 10 m grid")
        if factor > 1:  # nearest neighbour, no new information is created
            arrays[band] = np.repeat(np.repeat(arrays[band], factor, 0), factor, 1)
    return arrays, crs


def analyse(arrays):
    bands = {k: arrays[k].astype(float) * SCALE for k in ("green", "red", "nir", "swir16")}
    valid = valid_mask(arrays["scl"], bands.values())
    layers = {"ndvi": normalized_difference(bands["nir"], bands["red"]),
              "ndwi": normalized_difference(bands["green"], bands["nir"]),
              "mndwi": normalized_difference(bands["green"], bands["swir16"])}
    for layer in layers.values():
        layer[~valid] = np.nan
    return bands, valid, layers


def pictures(folder, bands, valid, layers):
    """Fixed colour scales so two dates can be compared; masked pixels are magenta."""
    from PIL import Image

    def save(name, rgb):
        rgb[~valid] = (255, 0, 255)
        Image.fromarray(rgb).save(folder / f"{name}.png")

    folder.mkdir(parents=True, exist_ok=True)
    colour = np.dstack([bands[k] for k in ("nir", "red", "green")])
    save("colour", np.clip(colour / 0.4 * 255, 0, 255).astype(np.uint8))
    share = np.clip((np.nan_to_num(layers["ndvi"]) + 0.2) / 1.0, 0, 1)[..., None]
    brown, green = np.array([166, 120, 70]), np.array([20, 120, 40])
    save("ndvi", (brown + (green - brown) * share).astype(np.uint8))
    water = np.nan_to_num(layers["ndwi"], nan=-1) > 0
    grey = np.clip(bands["red"] / 0.5 * 255, 0, 255).astype(np.uint8)
    rgb = np.dstack([grey, grey, grey])
    rgb[water] = (37, 125, 224)
    save("water", rgb)


def main():
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    results = []
    for entry in manifest["scenes"]:
        if not entry["boa_offset_applied"]:
            raise ValueError("Unexpected scaling: review the offset before computing")
        arrays, crs = read_scene(entry["scene"])
        bands, valid, layers = analyse(arrays)
        pictures(OUTPUT / entry["scene"], bands, valid, layers)
        share = float(valid.mean())
        usable = share >= config["min_valid_share"]
        total, largest = water_area(layers["ndwi"], valid)
        total_m, largest_m = water_area(layers["mndwi"], valid)
        results.append({
            "scene": entry["scene"], "date": entry["datetime"][:10], "crs": crs,
            "resolution_m": 10, "valid_share": round(share, 4), "usable": usable,
            "ndvi_median": round(float(np.nanmedian(layers["ndvi"])), 3) if usable else None,
            "vegetated_share_ndvi_over_0_4":
                round(float((layers["ndvi"][valid] > 0.4).mean()), 4) if usable else None,
            "water_km2_ndwi": total if usable else None,
            "largest_water_body_km2_ndwi": largest if usable else None,
            "water_km2_mndwi": total_m if usable else None,
            "largest_water_body_km2_mndwi": largest_m if usable else None})
    RESULTS.write_text(json.dumps({
        "kind": "satellite_estimate", "area": config["area"],
        "min_valid_share": config["min_valid_share"], "scenes": results}, indent=2) + "\n",
        encoding="utf-8")
    for row in results:
        print(row)


if __name__ == "__main__":
    main()
