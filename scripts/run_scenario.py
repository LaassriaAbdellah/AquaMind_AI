"""Solve a fictional scenario file and export it. Usage: python scripts/run_scenario.py [input.json]"""

import json
from pathlib import Path
import sys

from aquamind.config import PROJECT_ROOT, load_config, project_path
from aquamind.scenarios.export import to_payload, write_scenario
from aquamind.scenarios.inputs import scenario_from_dict
from aquamind.scenarios.solver import solve


def main() -> None:
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else PROJECT_ROOT / "configs/demo_scenario.json"
    result = solve(scenario_from_dict(json.loads(source.read_text(encoding="utf-8"))))
    path = write_scenario(result, project_path(load_config(), "scenarios", section="outputs"))
    payload = to_payload(result)
    print(f"{payload['label']} {payload['scenario_id']} : {result.status} {result.reason}".rstrip())
    for name, totals in payload["totals"].items():
        if totals:
            print(f"  {name}: déficit total {totals['total_deficit_m3']:.2f} m3, "
                  f"pondéré {totals['weighted_deficit']:.2f}")
    print(f"Export : {path}")


if __name__ == "__main__":
    main()
