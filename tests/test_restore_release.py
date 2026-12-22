"""M06-01: only a recorded timestamp may be put back. SCÉNARIO FICTIF."""

import hashlib
import importlib.util

import pytest

from aquamind.config import PROJECT_ROOT

spec = importlib.util.spec_from_file_location("restore", PROJECT_ROOT / "scripts/restore_release_timestamps.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def report(time: str, value: int) -> bytes:
    return f'{{"generated_at_utc": "{time}", "value": {value}}}'.encode()


def test_timestamp_is_restored_only_when_content_matches():
    frozen = report("2000-01-01", 1)
    digest = hashlib.sha256(frozen).hexdigest()
    assert module.restore(report("2001-02-03", 1), "2000-01-01", digest, "x") == frozen
    with pytest.raises(ValueError, match="beyond its timestamp"):
        module.restore(report("2001-02-03", 2), "2000-01-01", digest, "x")


def test_receipt_may_differ_by_time_only():
    recorded = {"evaluated_at_utc": "a", "predictions_sha256": "1"}
    assert module.same_receipt({**recorded, "evaluated_at_utc": "b"}, recorded)
    assert not module.same_receipt({**recorded, "predictions_sha256": "2"}, recorded)
