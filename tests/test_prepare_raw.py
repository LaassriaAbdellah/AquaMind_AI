"""Essential source preservation and conflict protection, offline fixtures."""

import hashlib

import pytest

from aquamind.data.prepare_raw import copy_verified


def test_verified_copy_preserves_source_and_reuses_identical_target(tmp_path):
    # SCÉNARIO FICTIF: bytes for a copy test, never exported as observations.
    content = b"source fixture\n"
    source = tmp_path / "original.csv"
    destination = tmp_path / "raw" / "original.csv"
    source.write_bytes(content)
    digest = hashlib.sha256(content).hexdigest()
    assert copy_verified(source, destination, len(content), digest) == "copied"
    modified = destination.stat().st_mtime_ns
    assert copy_verified(source, destination, len(content), digest) == "reused"
    assert destination.stat().st_mtime_ns == modified
    assert source.read_bytes() == destination.read_bytes() == content


@pytest.mark.parametrize("conflict", ["source", "destination"])
def test_verified_copy_refuses_changed_files_without_overwrite(tmp_path, conflict):
    content = b"expected fixture\n"
    source, destination = tmp_path / "original", tmp_path / "raw"
    source.write_bytes(content)
    if conflict == "source":
        source.write_bytes(b"changed")
    else:
        destination.write_bytes(b"keep existing raw")
    with pytest.raises(ValueError, match="M00 inventory"):
        copy_verified(source, destination, len(content), hashlib.sha256(content).hexdigest())
    if conflict == "source":
        assert not destination.exists()
        assert source.read_bytes() == b"changed"
    else:
        assert destination.read_bytes() == b"keep existing raw"
        assert source.read_bytes() == content
