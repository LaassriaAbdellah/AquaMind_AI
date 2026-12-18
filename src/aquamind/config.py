"""Read and validate the local MVP configuration without creating files."""

from datetime import date
import math
from pathlib import Path
import tomllib
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_config(root: Path = PROJECT_ROOT) -> dict[str, Any]:
    """Load configs/project.toml from an explicit repository root."""
    root = root.resolve()
    with (root / "configs/project.toml").open("rb") as handle:
        config = tomllib.load(handle)
    validate_config(config, root)
    return config


def project_path(config: dict[str, Any], name: str, root: Path = PROJECT_ROOT,
                 section: str = "paths") -> Path:
    """Resolve a configured repository-relative path, independent of cwd."""
    value = config[section][name]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{section}.{name}: expected a nonempty relative path")
    path = Path(value)
    root = root.resolve()
    resolved = (root / path).resolve()
    if path.is_absolute() or path.drive or not resolved.is_relative_to(root) or resolved == root:
        raise ValueError(f"{section}.{name}: path must stay inside the repository")
    return resolved


def validate_config(config: dict[str, Any], root: Path = PROJECT_ROOT) -> None:
    """Reject invalid geography, escaped paths and overlapping monthly periods."""
    required = {
        "paths": ("inputs", "raw", "interim", "processed", "reports", "models"),
        "outputs": ("climate_daily", "climate_monthly", "dam_observation", "source_registry",
                    "drought_monthly", "forecast", "scenarios"),
    }
    for section, names in required.items():
        for name in names:
            project_path(config, name, root, section)
    paths = [project_path(config, name, root) for name in required["paths"]]
    if len(set(paths)) != len(paths):
        raise ValueError("paths: input and output directories must be distinct")
    inputs = project_path(config, "inputs", root)
    for section in required:
        for name in required[section]:
            path = project_path(config, name, root, section)
            if (section, name) != ("paths", "inputs") and (path == inputs or inputs in path.parents):
                raise ValueError("Output directories and files must stay outside inputs")
    pilot = config["pilot"]
    for name, bound in (("latitude", 90), ("longitude", 180)):
        value = pilot[name]
        if type(value) not in (int, float) or not math.isfinite(value) or abs(value) > bound:
            raise ValueError(f"pilot.{name}: invalid coordinate")
    if not isinstance(pilot["grid_id"], str) or not pilot["grid_id"].strip():
        raise ValueError("pilot.grid_id: expected a nonempty identifier")
    if pilot["spatial_scope"] != "single_grid_point" or pilot["time_standard"] != "LST":
        raise ValueError("MVP expects a single NASA grid point in LST")
    if config["spi"]["window_months"] != 3 or config["spi"]["drought_threshold"] != -1:
        raise ValueError("MVP expects SPI-3 and drought threshold -1")
    forecast = config["forecast"]
    if forecast != {"target": "spi3", "horizon_months": 1, "split_by": "target_month"}:
        raise ValueError("MVP expects SPI-3(t+1), splits by target_month")
    periods = [(config["spi"]["reference_start"], config["spi"]["reference_end"])]
    periods.extend((config["splits"][name]["start"], config["splits"][name]["end"])
                   for name in ("train", "validation", "test"))
    previous_end = None
    for start, end in periods:
        if any(type(value) is not date or value.day != 1 for value in (start, end)):
            raise ValueError("Periods must use TOML dates on the first day of each month")
        if start > end or (previous_end is not None and start <= previous_end):
            raise ValueError("Reference and splits must be ordered and nonoverlapping")
        previous_end = end


if __name__ == "__main__":
    load_config()
    print("PASS: MVP configuration valid (no data read or written)")
