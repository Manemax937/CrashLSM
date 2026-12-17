"""One test per rule in docs/MODEL.md."""

import itertools

import pytest

from crashlsm.vfs.models import ADVERSARIAL
from crashlsm.vfs.simfs import SECTOR, SimFS


def images(fs: SimFS) -> list[dict[str, bytes]]:
    slots = fs.slots()
    return [
        fs.crash_image(dict(zip(slots, options, strict=True)))
        for options in itertools.product(*(range(n) for n in slots.values()))
    ]


def test_r1_operations_are_visible_immediately() -> None:
    fs = SimFS()
    f = fs.create("f")
    fs.append(f, b"abc")
    assert fs.listdir() == ["f"]
    assert fs.pread(f, 0, 10) == b"abc"


def test_r2_fsync_makes_data_and_size_durable() -> None:
    fs = SimFS(files={"f": b""})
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
    fs = SimFS(files={"f": b""})
    fs.append(fs.open("f"), b"a" * SECTOR + b"b" * SECTOR)
    found = {image["f"] for image in images(fs)}
    zero, a, b = bytes(SECTOR), b"a" * SECTOR, b"b" * SECTOR
    assert found == {b"", zero + zero, a + zero, zero + b, a + b}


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