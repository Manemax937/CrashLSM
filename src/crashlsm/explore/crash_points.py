"""Run a workload on SimFS, then walk every crash point in its trace."""

from collections.abc import Iterator, Mapping, Sequence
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
    marks: list[tuple[int, int]]  # trace length before and after each operation
    files: Mapping[str, bytes]  # the durable disk the run started from
    base: Sequence[Write]  # writes that are already durable on that disk


@dataclass(frozen=True)
class CrashPoint:
    k: int  # the first k disk operations happened, then the power failed
    issued: int  # operations that had started, counting the base
    synced: int  # the last operation acknowledged as synced, counting the base
    disk: SimFS  # the disk as it was at that moment


def run_workload(
    workload: Sequence[Write],
    model: PersistenceModel,
    files: Mapping[str, bytes] | None = None,
    base: Sequence[Write] = (),
) -> Run:
    """Start the database on `files` (already durable), then run the workload.

    `base` says what the database already holds on those files. Opening the database is part of
    the trace, so a crash during recovery is a crash point too.
    """
    fs = SimFS(model, files)
    db = DB.open(fs)
    marks = []
    for write in workload:
        start = len(fs.trace)
        apply(db, write)
        marks.append((start, len(fs.trace)))
    return Run(workload, model, fs, marks, dict(files or {}), tuple(base))


def crash_points(run: Run) -> Iterator[CrashPoint]:
    base = len(run.base)
    for k in range(len(run.fs.trace) + 1):
        issued = base + sum(start < k for start, _ in run.marks)
        acked = [i + 1 for i, (_, end) in enumerate(run.marks) if run.workload[i].sync and end <= k]
        disk = SimFS.replay(run.fs.trace[:k], run.model, run.files)
        yield CrashPoint(k, issued, base + max(acked, default=0), disk)
