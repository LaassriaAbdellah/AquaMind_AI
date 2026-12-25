"""V07-01: pick the weather grid cells that cover the Tensift basin.

Run: python -m aquamind.geospatial.zones
"""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SOURCE_DIR = ROOT / "data" / "external" / "hydrobasins"
ARCHIVE = SOURCE_DIR / "hybas_af_lev07_v1c.zip"
ARCHIVE_SHA256 = "85acb0f806c3f4812c2f7aeb04e6cf77a143d0b2b214c5f4765abb2fa4781d93"
OUTPUT = ROOT / "configs" / "grid_zones.geojson"

MARRAKECH = (-8.0, 31.6)  # lon, lat of the MVP point
# NASA POWER meteorology grid (MERRA-2): 0.5 deg latitude x 0.625 deg longitude.
LAT_STEP, LON_STEP = 0.5, 0.625
MIN_OVERLAP = 0.25  # share of a cell inside the basin needed to keep it
SAMPLES = 20  # sample points per cell side, used to estimate the overlap


def point_in_rings(x, y, rings):
    """Even-odd test, so holes are handled."""
    inside = False
    for ring in rings:
        for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                inside = not inside
    return inside


def cell_overlap(lon, lat, polygons, samples=SAMPLES):
    """Estimated share of the cell centred on (lon, lat) inside any polygon."""
    hits = 0
    for i in range(samples):
        x = lon + LON_STEP * ((i + 0.5) / samples - 0.5)
        for j in range(samples):
            y = lat + LAT_STEP * ((j + 0.5) / samples - 0.5)
            hits += any(point_in_rings(x, y, rings) for rings in polygons)
    return hits / samples**2


def select_cells(polygons, min_overlap=MIN_OVERLAP):
    points = [p for rings in polygons for ring in rings for p in ring]
    west, east = min(p[0] for p in points), max(p[0] for p in points)
    south, north = min(p[1] for p in points), max(p[1] for p in points)
    cells = []
    for i in range(round(west / LON_STEP) - 1, round(east / LON_STEP) + 2):
        for j in range(round(south / LAT_STEP) - 1, round(north / LAT_STEP) + 2):
            lon, lat = i * LON_STEP, j * LAT_STEP
            share = cell_overlap(lon, lat, polygons)
            if share >= min_overlap:
                cells.append({"lon": lon, "lat": lat, "basin_share": round(share, 3)})
    return sorted(cells, key=lambda c: (-c["lat"], c["lon"]))


def to_geojson(cells):
    features = []
    for cell in cells:
        lon, lat = cell["lon"], cell["lat"]
        w, e = lon - LON_STEP / 2, lon + LON_STEP / 2
        s, n = lat - LAT_STEP / 2, lat + LAT_STEP / 2
        features.append({
            "type": "Feature",
            "geometry": {"type": "Polygon",
                         "coordinates": [[[w, s], [e, s], [e, n], [w, n], [w, s]]]},
            "properties": {
                "grid_id": f"cell_{lat:.2f}N_{-lon:.3f}W",
                "centre_lon": lon,
                "centre_lat": lat,
                "basin_share": cell["basin_share"],
                "contains_mvp_point": w <= MARRAKECH[0] < e and s <= MARRAKECH[1] < n,
            },
        })
    return {
        "type": "FeatureCollection",
        "properties": {
            "crs": "WGS 84 longitude/latitude",
            "basin_source": "HydroBASINS v1c level 7 (Lehner and Grill 2013), www.hydrosheds.org",
            "basin_archive_sha256": ARCHIVE_SHA256,
            "rule": f"cells with at least {MIN_OVERLAP:.0%} of sampled area inside the basin",
            "status": "selected cells; no climate data acquired yet",
        },
        "features": features,
    }


def read_basin(path):
    """Polygons sharing the main basin of the sub-basin that holds Marrakech."""
    import shapefile  # optional dependency, see requirements-geo.txt

    reader = shapefile.Reader(str(path))
    main, polygons = [], []
    for record, shape in zip(reader.iterRecords(), reader.iterShapes()):
        ends = [*shape.parts, len(shape.points)]
        rings = [shape.points[a:b] for a, b in zip(ends, ends[1:])]
        polygons.append((record["MAIN_BAS"], record["SUB_AREA"], rings))
        if point_in_rings(*MARRAKECH, rings):
            main.append(record["MAIN_BAS"])
    if len(main) != 1:
        raise ValueError("Marrakech must fall in exactly one sub-basin")
    chosen = [(area, rings) for basin, area, rings in polygons if basin == main[0]]
    return main[0], sum(a for a, _ in chosen), [rings for _, rings in chosen]


def main():
    if hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("HydroBASINS archive differs from the recorded one")
    basin_id, area, polygons = read_basin(SOURCE_DIR / "hybas_af_lev07_v1c.shp")
    cells = select_cells(polygons)
    if not 5 <= len(cells) <= 20:
        raise ValueError(f"expected 5 to 20 cells, got {len(cells)}")
    OUTPUT.write_text(json.dumps(to_geojson(cells), indent=2) + "\n", encoding="utf-8")
    print(f"basin {basin_id}: {len(polygons)} sub-basins, {area:.0f} km2, {len(cells)} cells")
    for cell in cells:
        print(cell)


if __name__ == "__main__":
    main()
