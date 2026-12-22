"""One test per rule in docs/MODEL.md, then properties that span rules."""

import itertools

import pytest
from hypothesis import example, given, settings
from hypothesis import strategies as st

from crashlsm.vfs.models import ADVERSARIAL, POSIX_WEAK, STRICT, PersistenceModel
from crashlsm.vfs.simfs import SECTOR, SimFS, Slot

MODELS = [STRICT, POSIX_WEAK, ADVERSARIAL]


def images(fs: SimFS) -> list[dict[str, bytes]]:
    slots = fs.slots()
    return [
        fs.crash_image(dict(zip(slots, options, strict=True)))
        for options in itertools.product(*(range(n) for n in slots.values()))
    ]


def synced_file(model: PersistenceModel = POSIX_WEAK, content: bytes = b"") -> SimFS:
    return SimFS(model, {"f": content})


def test_r1_operations_are_visible_immediately() -> None:
    fs = SimFS()
    f = fs.create("f")
    fs.append(f, b"abc")
    assert fs.listdir() == ["f"]
    assert fs.pread(f, 0, 10) == b"abc"


def test_r2_fsync_makes_data_and_size_durable() -> None:
    fs = synced_file()
    f = fs.open("f")
    fs.append(f, b"x" * 700)
    fs.fsync(f)
    assert images(fs) == [{"f": b"x" * 700}]


def test_r3_fsync_does_not_persist_the_directory_entry() -> None:
    fs = SimFS()
    f = fs.create("f")
    fs.append(f, b"abc")
    fs.fsync(f)
    assert {} in images(fs)
    assert {"f": b"abc"} in images(fs)


def test_r4_fsync_dir_persists_names_but_not_data() -> None:
    fs = SimFS()
    f = fs.create("f")
    fs.append(f, b"abc")
    fs.fsync_dir()
    found = images(fs)
    assert all("f" in image for image in found)
    assert {"f": b""} in found
    assert {"f": b"abc"} in found


def test_r5_any_subset_of_unsynced_sectors_survives() -> None:
    fs = synced_file()
    fs.append(fs.open("f"), b"a" * SECTOR + b"b" * SECTOR)
    found = {image["f"] for image in images(fs)}
    zero, a, b = bytes(SECTOR), b"a" * SECTOR, b"b" * SECTOR
    assert found == {b"", zero + zero, a + zero, zero + b, a + b}


def test_r6_a_sector_may_hold_any_version_since_the_last_fsync() -> None:
    fs = synced_file()
    f = fs.open("f")
    for byte in (b"1", b"2", b"3"):
        fs.append(f, byte)
    full_size = {image["f"] for image in images(fs) if len(image["f"]) == 3}
    assert full_size == {b"\0\0\0", b"1\0\0", b"12\0", b"123"}


@pytest.mark.parametrize("model", [POSIX_WEAK, ADVERSARIAL])
def test_r7_synced_bytes_survive_later_appends(model: PersistenceModel) -> None:
    fs = synced_file(model, b"synced")
    fs.append(fs.open("f"), b"x" * SECTOR)
    assert all(image["f"].startswith(b"synced") for image in images(fs))


@pytest.mark.parametrize("model", [POSIX_WEAK, ADVERSARIAL])
def test_r8_size_can_persist_without_data(model: PersistenceModel) -> None:
    fs = synced_file(model)
    f = fs.open("f")
    fs.append(f, b"abc")
    lost = fs.crash_image({Slot("size", f): 1, Slot("sector", f, 0): 0})["f"]
    assert len(lost) == 3
    assert lost != b"abc"
    assert (lost == b"\0\0\0") == (model is POSIX_WEAK)


def test_r9_unsynced_truncate_may_leave_old_size_with_filler() -> None:
    fs = synced_file(content=b"abcdef")
    f = fs.open("f")
    fs.truncate(f, 2)
    assert {image["f"] for image in images(fs)} == {b"abcdef", b"ab\0\0\0\0", b"ab"}
    fs.fsync(f)
    assert images(fs) == [{"f": b"ab"}]


@pytest.mark.parametrize("model", [POSIX_WEAK, ADVERSARIAL])
def test_r10_rename_is_atomic(model: PersistenceModel) -> None:
    fs = SimFS(model, {"a": b"new", "b": b"old"})
    fs.rename("a", "b")
    assert images(fs) == [{"a": b"new", "b": b"old"}, {"b": b"new"}]


def test_r11_namespace_order_depends_on_the_model() -> None:
    def surviving(model: PersistenceModel) -> list[set[str]]:
        fs = SimFS(model)
        fs.create("first")
        fs.create("second")
        return [set(image) for image in images(fs)]

    assert {"second"} not in surviving(POSIX_WEAK)
    assert {"second"} in surviving(ADVERSARIAL)


def test_r12_strict_has_exactly_one_image_equal_to_the_live_view() -> None:
    fs = SimFS(STRICT)
    f = fs.create("f")
    fs.append(f, b"abc")
    fs.create("g")
    fs.rename("g", "h")
    assert images(fs) == [{"f": b"abc", "h": b""}]


def workload(fs: SimFS) -> None:
    f = fs.create("wal")
    fs.fsync_dir()
    fs.append(f, b"r" * 600)
    fs.fsync(f)
    g = fs.create("tmp")
    fs.append(g, b"manifest")
    fs.rename("tmp", "MANIFEST")
    fs.truncate(f, 10)
    fs.unlink("wal")


def test_same_calls_give_the_same_trace_hash() -> None:
    hashes = set()
    for _ in range(100):
        fs = SimFS()
        workload(fs)
        hashes.add(fs.trace_hash())
    assert len(hashes) == 1


def test_replay_rebuilds_every_crash_point() -> None:
    fs = SimFS(ADVERSARIAL)
    workload(fs)
    again = SimFS.replay(fs.trace, ADVERSARIAL)
    assert again.trace_hash() == fs.trace_hash()
    assert images(again) == images(fs)
    for k in range(len(fs.trace) + 1):
        assert SimFS.replay(fs.trace[:k], ADVERSARIAL).trace == fs.trace[:k]


def test_incomplete_choice_is_rejected() -> None:
    fs = SimFS()
    fs.create("f")
    with pytest.raises(ValueError):
        fs.crash_image({})


steps = st.lists(
    st.one_of(
        st.tuples(st.just("append"), st.integers(0, 3 * SECTOR)),
        st.tuples(st.just("truncate"), st.integers(0, 3 * SECTOR)),
        st.tuples(st.just("fsync"), st.just(0)),
    ),
    max_size=8,
)


@settings(max_examples=300, deadline=None)
@given(st.sampled_from(MODELS), st.binary(max_size=2 * SECTOR), steps)
@example(POSIX_WEAK, b"", [("append", 1), ("truncate", 0)])
def test_extreme_choices_equal_the_durable_and_live_views(
    model: PersistenceModel, initial: bytes, ops: list[tuple[str, int]]
) -> None:
    fs = synced_file(model, initial)
    f = fs.open("f")
    durable = initial
    for number, (kind, amount) in enumerate(ops):
        if kind == "append":
            fs.append(f, bytes([number + 1]) * amount)
        elif kind == "truncate":
            fs.truncate(f, amount)
        else:
            fs.fsync(f)
        if kind == "fsync" or model is STRICT:
            durable = fs.pread(f, 0, fs.size(f))
    live = fs.pread(f, 0, fs.size(f))
    assert fs.crash_image(fs.everything_persisted()) == {"f": live}
    assert fs.crash_image(fs.nothing_persisted()) == {"f": durable}
