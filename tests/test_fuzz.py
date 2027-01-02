from crashlsm.explore.fuzz import fuzz
from crashlsm.vfs.models import POSIX_WEAK, STRICT


def test_fuzz_is_reproducible() -> None:
    first = fuzz(7, 3, POSIX_WEAK, writes=8, limit=64)
    second = fuzz(7, 3, POSIX_WEAK, writes=8, limit=64)
    assert first.images == second.images
    assert first.failures == second.failures


def test_fuzz_finds_m1_and_correct_engine_has_no_false_alarm() -> None:
    buggy = fuzz(3, 20, POSIX_WEAK, writes=10, bug="M1", flushes=True, limit=64)
    assert buggy.failures
    correct = fuzz(3, 20, STRICT, writes=10, limit=64)
    assert not correct.failures
