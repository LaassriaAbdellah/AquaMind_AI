"""V08-01: cut a small window out of public Sentinel-2 L2A scenes.

Run (network): python -m aquamind.geospatial.imagery
Existing clips are kept; nothing is overwritten.
"""

import hashlib
import json
import math
from urllib.request import Request, urlopen

from aquamind.config import PROJECT_ROOT

CONFIG = PROJECT_ROOT / "configs" / "imagery.json"
CLIPS = PROJECT_ROOT / "data" / "external" / "sentinel2"
MANIFEST = PROJECT_ROOT / "docs" / "v08_01_manifest.json"


def snapped_bounds(bounds, step=20):
    """Align on the 20 m grid so 10 m and 20 m bands cover exactly the same ground."""
    west, south, east, north = bounds
    return (math.floor(west / step) * step, math.floor(south / step) * step,
            math.ceil(east / step) * step, math.ceil(north / step) * step)


def get_item(config, scene):
    url = f"{config['catalogue']}/collections/{config['collection']}/items/{scene}"
    with urlopen(Request(url, headers={"User-Agent": "research-client"}), timeout=90) as reply:
        return json.load(reply)


def clip(url, bbox, target):
    """Read only the needed window of a cloud-optimised GeoTIFF."""
    import rasterio
    from rasterio.warp import transform_bounds
    from rasterio.windows import from_bounds

    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"), rasterio.open(url) as source:
        bounds = snapped_bounds(transform_bounds("EPSG:4326", source.crs, *bbox))
        window = from_bounds(*bounds, source.transform).round_offsets().round_lengths()
        data = source.read(1, window=window)
        profile = dict(driver="GTiff", height=data.shape[0], width=data.shape[1], count=1,
                       dtype=data.dtype, crs=source.crs, nodata=source.nodata,
                       transform=source.window_transform(window), compress="deflate")
    with rasterio.open(target, "w", **profile) as output:
        output.write(data, 1)


def main():
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    scenes = []
    for scene in config["scenes"]:
        item = get_item(config, scene)
        folder = CLIPS / scene
        folder.mkdir(parents=True, exist_ok=True)
        files = {}
        for band in config["bands"]:
            url, target = item["assets"][band]["href"], folder / f"{band}.tif"
            if not target.exists():
                clip(url, config["bbox_lon_lat"], target)
            content = target.read_bytes()
            files[band] = {"source_url": url, "bytes": len(content),
                           "sha256": hashlib.sha256(content).hexdigest()}
        properties = item["properties"]
        scenes.append({"scene": scene, "datetime": properties["datetime"],
                       "cloud_cover_scene_pct": properties["eo:cloud_cover"],
                       "processing_baseline": properties.get("s2:processing_baseline"),
                       "boa_offset_applied": properties.get("earthsearch:boa_offset_applied"),
                       "files": files})
        print(scene, {b: f["bytes"] for b, f in files.items()})
    MANIFEST.write_text(json.dumps({
        "area": config["area"], "bbox_lon_lat": config["bbox_lon_lat"],
        "attribution": "Contains modified Copernicus Sentinel data 2026; COG distribution: "
                       "Earth Search (Element 84) on AWS Open Data",
        "licence_notice": "https://sentinel.esa.int/documents/247904/690755/"
                          "Sentinel_Data_Legal_Notice",
        "scenes": scenes}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
