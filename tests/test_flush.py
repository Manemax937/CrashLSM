import pytest

from crashlsm.engine.bugs import planted
from crashlsm.explore.explorer import explore
from crashlsm.explore.nested import explore_nested
from crashlsm.explore.oracle import reference_state
from crashlsm.explore.workload import Flush, Op, Write, generate, keys_of
from crashlsm.vfs.models import ADVERSARIAL, POSIX_WEAK, STRICT

SEEDS = range(6)


def test_flushes_are_off_by_default_and_the_workload_is_unchanged() -> None:
    assert generate(3, 12) == generate(3, 12, flushes=False)
    assert not any(isinstance(op, Flush) for op in generate(3, 12))


def test_flush_workloads_are_reproducible_and_really_contain_flushes() -> None:
    assert generate(5, 30, flushes=True) == generate(5, 30, flushes=True)
    assert any(isinstance(op, Flush) for op in generate(5, 30, flushes=True))


def test_a_flush_changes_nothing_in_the_reference_state() -> None:
    workload: list[Op] = [Write(b"a", b"1"), Flush(), Write(b"a", b"2")]
    assert reference_state(workload, 1) == {b"a": b"1"}
    assert reference_state(workload, 2) == {b"a": b"1"}
    assert reference_state(workload, 3) == {b"a": b"2"}
    assert keys_of(workload) == [b"a"]


@pytest.mark.parametrize("model", [STRICT, POSIX_WEAK, ADVERSARIAL], ids=lambda m: m.name)
@pytest.mark.parametrize("value_size", [0, 300])
def test_the_correct_engine_passes_with_flushes(value_size: int, model) -> None:  # type: ignore[no-untyped-def]
    for seed in SEEDS:
        workload = generate(seed, 8, value_size=value_size, flushes=True)
        assert not explore(workload, model, limit=256, seed=seed).failures


def test_the_correct_engine_passes_nested_with_flushes() -> None:
    for seed in range(3):
        workload = generate(seed, 6, flushes=True)
        report = explore_nested(workload, POSIX_WEAK, seed=seed, limit=128, flushes=True)
        assert not report.failures


def caught(bug: str, model, nested: bool = False) -> int:  # type: ignore[no-untyped-def]
    hits = 0
    for seed in SEEDS:
        with planted(bug):
            workload = generate(seed, 8, flushes=True)
            if nested:
                report = explore_nested(workload, model, seed=seed, limit=128, flushes=True)
            else:
                report = explore(workload, model, limit=128, seed=seed)
        hits += bool(report.failures)
    return hits


def test_m2_lost_rename_is_caught_as_a_durability_failure_only_on_a_weak_disk() -> None:
    assert caught("M2", POSIX_WEAK) >= 5
    assert caught("M2", STRICT) == 0
    with planted("M2"):
        report = explore(generate(3, 10, flushes=True), POSIX_WEAK, limit=128, seed=3)
    assert report.failures[0].violation.invariant.startswith("I1")


def test_m6_unsynced_table_is_caught_as_a_failed_recovery_only_on_a_weak_disk() -> None:
    assert caught("M6", POSIX_WEAK) >= 3
    assert caught("M6", STRICT) == 0


def test_m8_is_invisible_to_plain_exploration_and_caught_by_nested_exploration() -> None:
    assert caught("M8", POSIX_WEAK) == 0
    assert caught("M8", POSIX_WEAK, nested=True) >= 4
