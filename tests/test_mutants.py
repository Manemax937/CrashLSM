"""The planted bugs: each must be caught under posix-weak, and not under strict."""

import pytest

from crashlsm.engine.bugs import KNOWN, active, planted
from crashlsm.explore.explorer import Report, explore
from crashlsm.explore.workload import generate
from crashlsm.vfs.models import ADVERSARIAL, POSIX_WEAK, STRICT, PersistenceModel

# bug, value size that makes it visible, the violations it should cause
CASES = [
    ("M1", 0, {"I1 durability"}),
    ("M4", 300, {"I3 no phantoms"}),
    ("M5", 700, {"I1 durability", "I2 no holes"}),
]


def sweep(model: PersistenceModel, size: int) -> list[Report]:
    return [explore(generate(s, 10, value_size=size), model, limit=200, seed=s) for s in range(10)]


@pytest.mark.parametrize(("bug", "size", "expected"), CASES)
def test_planted_bug_is_caught_under_posix_weak(bug: str, size: int, expected: set[str]) -> None:
    with planted(bug):
        reports = sweep(POSIX_WEAK, size)
    found = {f.violation.invariant for r in reports for f in r.failures}
    assert found
    assert found <= expected


@pytest.mark.parametrize(("bug", "size", "expected"), CASES)
def test_strict_model_is_the_control(bug: str, size: int, expected: set[str]) -> None:
    with planted(bug):
        assert all(not r.failures for r in sweep(STRICT, size))


@pytest.mark.parametrize("size", [0, 300, 700])
@pytest.mark.parametrize("model", [POSIX_WEAK, ADVERSARIAL], ids=lambda m: m.name)
def test_correct_database_has_no_false_alarms(model: PersistenceModel, size: int) -> None:
    assert all(not r.failures for r in sweep(model, size))


def test_small_records_hide_torn_payload_bugs() -> None:
    """A record that never spans a sector cannot be torn inside its payload."""
    with planted("M4"):
        assert all(not r.failures for r in sweep(POSIX_WEAK, 0))


def test_planted_restores_state_and_rejects_unknown_names() -> None:
    with planted("M1"):
        assert active("M1")
    assert not active("M1")
    with pytest.raises(ValueError), planted("M99"):
        pass
    assert set(KNOWN) == {"M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8", "N1", "N2"}
