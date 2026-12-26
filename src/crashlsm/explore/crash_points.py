from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from crashlsm.engine.db import DB
from crashlsm.explore.workload import Write, apply
from crashlsm.vfs.models import PersistenceModel
from crashlsm.vfs.simfs import SimFS


@dataclass(frozen=True)
class Run:
    workload: Sequence[Write]
    model: PersistenceModel
    fs: SimFS
    marks: list[tuple[int, int]]


@dataclass(frozen=True)
class CrashPoint:
    k: int
    issued: int
    synced: int
    disk: SimFS


def run_workload(workload: Sequence[Write], model: PersistenceModel) -> Run:
    fs = SimFS(model)
    db = DB.open(fs)
    marks = []
    for write in workload:
        start = len(fs.trace)
        apply(db, write)
        marks.append((start, len(fs.trace)))
    return Run(workload, model, fs, marks)


def crash_points(run: Run) -> Iterator[CrashPoint]:
    for k in range(len(run.fs.trace) + 1):
        issued = sum(start < k for start, _ in run.marks)
        acked = [i + 1 for i, (_, end) in enumerate(run.marks) if run.workload[i].sync and end <= k]
        disk = SimFS.replay(run.fs.trace[:k], run.model)
        yield CrashPoint(k, issued, max(acked, default=0), disk)
