"""Crash during recovery (I5) and keep using the database after recovery (I6)."""

import pytest

from crashlsm.engine.bugs import planted
from crashlsm.engine.db import DB
from crashlsm.explore.explorer import Report, explore
from crashlsm.explore.nested import explore_nested
from crashlsm.explore.workload import Write, generate
from crashlsm.vfs.models import ADVERSARIAL, POSIX_WEAK, STRICT, PersistenceModel
from crashlsm.vfs.simfs import SimFS


def sweep(model: PersistenceModel, size: int = 0) -> list[Report]:
    return [
        explore_nested(generate(s, 8, value_size=size), model, limit=200, seed=s, value_size=size)
        for s in range(8)
    ]


def invariants(reports: list[Report]) -> set[str]:
    return {f.violation.invariant for r in reports for f in r.failures}


@pytest.mark.parametrize("size", [0, 300])
@pytest.mark.parametrize("model", [STRICT, POSIX_WEAK, ADVERSARIAL], ids=lambda m: m.name)
def test_correct_database_has_no_false_alarms(model: PersistenceModel, size: int) -> None:
    reports = sweep(model, size)
    assert invariants(reports) == set()
    assert all(r.nested_runs > 0 for r in reports)


def test_leaving_the_damaged_tail_breaks_i6() -> None:
    with planted("N1"):
        assert invariants(sweep(POSIX_WEAK)) == {"I6 usable after recovery"}
        assert invariants(sweep(STRICT)) == set()


def test_the_first_exploration_alone_cannot_see_n1() -> None:
    with planted("N1"):
        assert all(not explore(generate(s, 8), POSIX_WEAK, limit=200).failures for s in range(8))


def test_rewriting_the_log_in_place_breaks_i5() -> None:
    with planted("N2"):
        assert "I5 idempotent recovery" in invariants(sweep(POSIX_WEAK))
        assert "I5 idempotent recovery" in invariants(sweep(STRICT))


def test_a_nested_failure_remembers_the_first_crash() -> None:
    with planted("N1"):
        failures = [f for r in sweep(POSIX_WEAK) for f in r.failures]
    assert failures
    assert all(f.parent is not None for f in failures)


def test_a_run_can_start_from_a_recovered_disk() -> None:
    fs = SimFS()
    DB.open(fs).put(b"a", b"1", sync=True)
    disk = fs.crash_image(fs.nothing_persisted())
    base = [Write(b"a", b"1", sync=True)]
    more = [Write(b"b", b"2", sync=True)]
    assert explore(more, POSIX_WEAK, files=disk, base=base).failures == []


def test_a_wrong_base_is_reported() -> None:
    base = [Write(b"a", b"1", sync=True)]
    report = explore([Write(b"b", b"2", sync=True)], POSIX_WEAK, files={}, base=base)
    found = {f.violation.invariant for f in report.failures}
    assert found
    assert found <= {"I1 durability", "I2 no holes"}
