"""Rebuild on a new machine: put back the recorded generation times of the release.

Two M02 reports and the M03 evaluation receipt embed their generation time, and
the recorded fingerprints cover it. A rebuild with identical science would be
refused. Only that field is put back, and only when everything else is equal.

    reports     after spi_validation, before drought
    evaluation  replaces `python -m aquamind.models.evaluation --evaluate`
"""

import argparse
import hashlib
import json
from pathlib import Path

from aquamind.models.evaluation import run_evaluation

ROOT = Path(__file__).resolve().parents[1]
RECORDED = {  # generation times of the frozen release M02-SPI3-v1
    "artifacts/reports/spi3/implementation_summary.json": "2026-12-18T16:04:34.260157+00:00",
    "artifacts/reports/spi3/validation/summary.json": "2026-12-18T21:32:40.104998+00:00",
}


def restore(content: bytes, recorded: str, expected_sha256: str, name: str) -> bytes:
    """Return the frozen bytes, or refuse if anything besides the timestamp differs."""
    current = json.loads(content)["generated_at_utc"]
    patched = content.replace(current.encode(), recorded.encode(), 1)
    if hashlib.sha256(patched).hexdigest() != expected_sha256:
        raise ValueError(f"{name}: differs from the frozen release beyond its timestamp; left unchanged")
    return patched


def restore_reports() -> None:
    frozen = json.loads((ROOT / "docs/m02_freeze_manifest.json").read_text(encoding="utf-8"))["release"]["files"]
    # Check every file before writing any of them.
    pending = {name: restore((ROOT / name).read_bytes(), recorded, frozen[name]["sha256"], name)
               for name, recorded in RECORDED.items()}
    for name, content in pending.items():
        if content != (ROOT / name).read_bytes():
            (ROOT / name).write_bytes(content)
        print(f"FROZEN: {name}")


def same_receipt(rebuilt: dict, recorded: dict) -> bool:
    """Equal in every field except the evaluation time, predictions checksum included."""
    return {**rebuilt, "evaluated_at_utc": None} == {**recorded, "evaluated_at_utc": None}


def restore_evaluation() -> None:
    """Replicate the recorded test predictions; never a new or tuned evaluation."""
    path = ROOT / "artifacts/reports/final_evaluation/evaluation_receipt.json"
    recorded = json.loads((ROOT / "docs/m03_03_test_result.json").read_text(encoding="utf-8"))["receipt"]
    try:
        run_evaluation(ROOT, evaluate=True)
    except ValueError:
        # A rebuild stops on the receipt time, after writing predictions and receipt.
        if not path.is_file():
            raise
    if not same_receipt(json.loads(path.read_text(encoding="utf-8")), recorded):
        raise ValueError("Rebuilt predictions or inputs differ from the recorded evaluation")
    path.write_text(json.dumps(recorded, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    run_evaluation(ROOT)  # fails unless every metric equals the recorded result
    print("FROZEN: evaluation receipt; predictions and metrics identical")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["reports", "evaluation"])
    {"reports": restore_reports, "evaluation": restore_evaluation}[parser.parse_args().stage]()
