import itertools
import math
from dataclasses import dataclass, field

import pytest

import crashlsm.engine.db as db_module
from crashlsm.engine.db import DB
from crashlsm.engine.wal import Record, append_record
from crashlsm.vfs.interface import VFS, FileId
from crashlsm.vfs.models import ADVERSARIAL, POSIX_WEAK, STRICT, PersistenceModel
from crashlsm.vfs.simfs import SimFS

WORKLOAD: list[tuple[bytes, bytes | None, bool]] = [
    (b"a", b"1", False),
    (b"b", b"2", False),
    (b"a", None, False),
    (b"c", b"3", True),
    (b"a", b"4", False),
]

KEYS = [b"a", b"b", b"c"]
MAX_IMAGES = 5000


@dataclass
class Report:
    crash_points: int = 0
    images: int = 0
    violations: list[str] = field(default_factory=list)


def state_after(n: int) -> dict[bytes, bytes | None]:
    state: dict[bytes, bytes | None] = dict.fromkeys(KEYS)
    for key, value, _ in WORKLOAD[:n]:
        state[key] = value
    return state


def run_workload(model: PersistenceModel) -> tuple[SimFS, list[tuple[int, int]]]:
    fs = SimFS(model)
    db = DB.open(fs)
    marks = []
    for key, value, sync in WORKLOAD:
        start = len(fs.trace)
        if value is None:
            db.delete(key, sync=sync)
        else:
            db.put(key, value, sync=sync)
        marks.append((start, len(fs.trace)))

    return fs, marks


def explore(model: PersistenceModel) -> Report:
    fs, marks = run_workload(model)
    report = Report()
    for k in range(len(fs.trace) + 1):
        crashed = SimFS.replay(fs.trace[:k], model)
        issued = sum(start < k for start, _ in marks)
        acked = [i + 1 for i, (_, end) in enumerate(marks) if WORKLOAD[i][2] and end <= k]
        synced = max(acked, default=0)
        issued = sum(start < k for start, _ in marks)
        allowed = [state_after(n) for n in range(synced, issued + 1)]
        slots = crashed.slots()
        assert math.prod(slots.values()) <= MAX_IMAGES
        report.crash_points += 1
        for options in itertools.product(*(range(n) for n in slots.values())):
            image = crashed.crash_image(dict(zip(slots, options, strict=True)))
            recovered = DB.open(SimFS(model, image))
            state = {key: recovered.get(key) for key in KEYS}
            report.images += 1
            if state not in allowed:
                report.violations.append(
                    f"crash point {k} : recovered {state}"
                    f"allowed states are after {synced} to {issued} operations "
                )
    return report


@pytest.mark.parametrize("model", [STRICT, POSIX_WEAK, ADVERSARIAL], ids=lambda m: m.name)
def test_correct_database_survives_every_crash_point(model: PersistenceModel) -> None:
    report = explore(model)
    assert report.violations == []
    assert report.images >= report.crash_points


def test_explorer_catches_an_acknowledged_write_that_was_never_synced(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def forgetful(fs: VFS, file: FileId, record: Record, *, sync: bool) -> None:
        append_record(fs, file, record, sync=False)

    monkeypatch.setattr(db_module, "append_record", forgetful)
    assert explore(POSIX_WEAK).violations
    assert explore(STRICT).violations == []
