import itertools

import pytest

from crashlsm.engine.bugs import planted
from crashlsm.engine.manifest import (
    MANIFEST,
    CorruptManifest,
    Manifest,
    decode_manifest,
    encode_manifest,
    files_named,
    read_manifest,
    wal_name,
    write_manifest,
)
from crashlsm.vfs.models import ADVERSARIAL, POSIX_WEAK, STRICT, PersistenceModel
from crashlsm.vfs.simfs import SimFS

OLD = Manifest(wal=1, tables=(), flushed_seq=0, next_number=2)
NEW = Manifest(wal=3, tables=(2,), flushed_seq=17, next_number=4)


def test_round_trip() -> None:
    assert decode_manifest(encode_manifest(NEW)) == NEW


def test_changing_any_single_byte_is_detected() -> None:
    good = encode_manifest(NEW)
    for position in range(len(good)):
        damaged = bytearray(good)
        damaged[position] ^= 0xFF
        with pytest.raises(CorruptManifest):
            decode_manifest(bytes(damaged))


def test_every_truncation_and_zeros_are_detected() -> None:
    good = encode_manifest(NEW)
    for cut in range(len(good)):
        with pytest.raises(CorruptManifest):
            decode_manifest(good[:cut])
    with pytest.raises(CorruptManifest):
        decode_manifest(bytes(50))


def test_files_named_lists_what_the_manifest_keeps_alive() -> None:
    assert files_named(NEW) == {MANIFEST, wal_name(3), "sst-000002.sst"}


def test_a_new_database_has_no_manifest() -> None:
    assert read_manifest(SimFS()) is None


def test_a_written_manifest_is_durable_when_the_call_returns() -> None:
    fs = SimFS()
    write_manifest(fs, OLD)
    survivor = SimFS(files=fs.crash_image(fs.nothing_persisted()))
    assert read_manifest(survivor) == OLD


def crash_everywhere(model: PersistenceModel) -> list[Manifest | str | None]:
    """Replace OLD with NEW on a disk, crash at every point, and read what is left."""
    start = {MANIFEST: encode_manifest(OLD)}
    fs = SimFS(model, start)
    write_manifest(fs, NEW)
    found: list[Manifest | str | None] = []
    for k in range(len(fs.trace) + 1):
        disk = SimFS.replay(fs.trace[:k], model, start)
        slots = disk.slots()
        for options in itertools.product(*(range(n) for n in slots.values())):
            image = disk.crash_image(dict(zip(slots, options, strict=True)))
            try:
                found.append(read_manifest(SimFS(model, image)))
            except CorruptManifest as error:
                found.append(f"corrupt: {error}")
    return found


@pytest.mark.parametrize("model", [STRICT, POSIX_WEAK, ADVERSARIAL], ids=lambda m: m.name)
def test_a_crash_leaves_the_old_manifest_or_the_new_one_never_a_mix(
    model: PersistenceModel,
) -> None:
    assert set(crash_everywhere(model)) <= {OLD, NEW}


@pytest.mark.parametrize("model", [STRICT, POSIX_WEAK], ids=lambda m: m.name)
def test_planted_m3_leaves_a_torn_manifest(model: PersistenceModel) -> None:
    """Truncate-then-write is two steps, so it is torn even on a perfect disk."""
    with planted("M3"):
        found = crash_everywhere(model)
    assert any(isinstance(item, str) for item in found)


def test_planted_m2_is_not_durable_when_the_call_returns() -> None:
    fs = SimFS(files={MANIFEST: encode_manifest(OLD)})
    with planted("M2"):
        write_manifest(fs, NEW)
    survivor = SimFS(files=fs.crash_image(fs.nothing_persisted()))
    assert read_manifest(survivor) == OLD
