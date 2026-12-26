"""Crash the WAL-only database at every point of a small workload."""

import pytest

from crashlsm.engine.bugs import planted
from crashlsm.explore.explorer import explore
from crashlsm.explore.workload import Write
from crashlsm.vfs.models import ADVERSARIAL, POSIX_WEAK, STRICT, PersistenceModel

WORKLOAD = [
    Write(b"a", b"1"),
    Write(b"b", b"2", sync=True),
    Write(b"a", None),
    Write(b"c", b"3", sync=True),
    Write(b"a", b"4"),
]


@pytest.mark.parametrize("model", [STRICT, POSIX_WEAK, ADVERSARIAL], ids=lambda m: m.name)
def test_correct_database_survives_every_crash_point(model: PersistenceModel) -> None:
    report = explore(WORKLOAD, model)
    assert report.failures == []
    assert report.skipped == 0


def test_explorer_catches_an_acknowledged_write_that_was_never_synced() -> None:
    with planted("M1"):
        report = explore(WORKLOAD, POSIX_WEAK)
        assert {f.violation.invariant for f in report.failures} == {"I1 durability"}
        assert explore(WORKLOAD, STRICT).failures == []
