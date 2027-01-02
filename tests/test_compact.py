import pytest

from crashlsm.engine.bugs import planted
from crashlsm.engine.db import DB
from crashlsm.explore.explorer import explore
from crashlsm.explore.workload import generate
from crashlsm.vfs.models import ADVERSARIAL, POSIX_WEAK, STRICT
from crashlsm.vfs.simfs import SimFS


def test_compaction_keeps_live_values_and_drops_tombstones() -> None:
    fs = SimFS()
    db = DB.open(fs)
    db.put(b"a", b"1")
    db.put(b"b", b"2")
    db.flush()
    db.put(b"a", b"3")
    db.delete(b"b")
    db.compact()

    assert db.get(b"a") == b"3"
    assert db.get(b"b") is None
    assert len(db._tables) == 1


def test_compaction_restarts_with_the_same_reads() -> None:
    fs = SimFS()
    db = DB.open(fs)
    db.put(b"a", b"1")
    db.flush()
    db.put(b"a", b"2")
    db.delete(b"b")
    db.compact()

    again = DB.open(fs)
    assert again.get(b"a") == b"2"
    assert again.get(b"b") is None


@pytest.mark.parametrize("model", [STRICT, POSIX_WEAK, ADVERSARIAL], ids=lambda m: m.name)
def test_correct_engine_has_no_compaction_crash_violations(model) -> None:  # type: ignore[no-untyped-def]
    for seed in range(6):
        workload = generate(seed, 8, value_size=300, flushes=True, compacts=True)
        assert not explore(workload, model, limit=256, seed=seed).failures


def test_m7_is_caught_by_weak_disks_but_not_strict() -> None:
    workload = generate(1, 20, value_size=300, flushes=True, compacts=True)
    weak = []
    for seed in range(6):
        with planted("M7"):
            weak.append(explore(workload, POSIX_WEAK, limit=256, seed=seed).failures)
    assert any(weak)

    with planted("M7"):
        assert not explore(workload, STRICT, limit=256, seed=3).failures
