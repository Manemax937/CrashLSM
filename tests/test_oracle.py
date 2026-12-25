from crashlsm.explore.oracle import check, reference_state
from crashlsm.explore.workload import Write, generate

WORKLOAD = [
    Write(b"a", b"1"),
    Write(b"b", b"2", sync=True),
    Write(b"a", None),
    Write(b"c", b"3", sync=True),
]


def test_same_seed_gives_the_same_workload() -> None:
    assert generate(7, 20) == generate(7, 20)
    assert generate(7, 20) != generate(8, 20)


def test_reference_state_applies_a_prefix() -> None:
    assert reference_state(WORKLOAD, 0) == {b"a": None, b"b": None, b"c": None}
    assert reference_state(WORKLOAD, 3) == {b"a": None, b"b": b"2", b"c": None}


def test_every_state_between_synced_and_issued_is_allowed() -> None:
    for n in (2, 3, 4):
        assert check(WORKLOAD, issued=4, synced=2, recovered=reference_state(WORKLOAD, n)) is None


def test_losing_a_synced_write_violates_durability() -> None:
    violation = check(WORKLOAD, issued=4, synced=2, recovered=reference_state(WORKLOAD, 1))
    assert violation is not None
    assert violation.invariant == "I1 durability"


def test_a_state_from_the_future_is_rejected() -> None:
    violation = check(WORKLOAD, issued=2, synced=0, recovered=reference_state(WORKLOAD, 4))
    assert violation is not None
    assert violation.invariant == "I1 durability"


def test_a_value_never_written_is_a_phantom() -> None:
    recovered = {b"a": b"garbage", b"b": b"2", b"c": None}
    violation = check(WORKLOAD, issued=4, synced=0, recovered=recovered)
    assert violation is not None
    assert violation.invariant == "I3 no phantoms"


def test_a_later_write_without_an_earlier_one_is_a_hole() -> None:
    recovered = {b"a": b"1", b"b": None, b"c": b"3"}
    violation = check(WORKLOAD, issued=4, synced=0, recovered=recovered)
    assert violation is not None
    assert violation.invariant == "I2 no holes"
