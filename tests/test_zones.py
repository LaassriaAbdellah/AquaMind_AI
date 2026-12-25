"""Fictional geometries only."""

import json

from aquamind.geospatial import zones

SQUARE = [(0.0, 0.0), (4.0, 0.0), (4.0, 4.0), (0.0, 4.0), (0.0, 0.0)]
HOLE = [(1.0, 1.0), (3.0, 1.0), (3.0, 3.0), (1.0, 3.0), (1.0, 1.0)]


def test_point_in_rings_handles_hole():
    assert zones.point_in_rings(0.5, 0.5, [SQUARE, HOLE])
    assert not zones.point_in_rings(2.0, 2.0, [SQUARE, HOLE])
    assert not zones.point_in_rings(5.0, 2.0, [SQUARE])


def test_overlap_and_selection_threshold():
    half = [(-1.0, -1.0), (0.0, -1.0), (0.0, 1.0), (-1.0, 1.0), (-1.0, -1.0)]
    assert zones.cell_overlap(0.0, 0.0, [[half]]) == 0.5
    cells = zones.select_cells([[SQUARE]])
    assert cells and all(c["basin_share"] >= zones.MIN_OVERLAP for c in cells)


def test_versioned_zones_are_consistent():
    data = json.loads(zones.OUTPUT.read_text(encoding="utf-8"))
    features = data["features"]
    assert 5 <= len(features) <= 20
    assert len({f["properties"]["grid_id"] for f in features}) == len(features)
    assert sum(f["properties"]["contains_mvp_point"] for f in features) == 1
    for feature in features:
        ring = feature["geometry"]["coordinates"][0]
        assert ring[0] == ring[-1]
        assert all(-11 < x < -6 and 30 < y < 34 for x, y in ring)
