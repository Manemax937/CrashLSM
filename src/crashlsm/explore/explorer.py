"""Crash a workload at every point, recover from every chosen disk, ask the oracle."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from crashlsm.engine.db import DB
from crashlsm.explore.crash_points import Run, crash_points, run_workload
from crashlsm.explore.images import Choice, choices, total
from crashlsm.explore.oracle import Violation, check
from crashlsm.explore.workload import Write
from crashlsm.vfs.models import PersistenceModel
from crashlsm.vfs.simfs import SimFS


@dataclass(frozen=True)
class Failure:
    """Enough to rebuild the exact disk: the crash point and the choice made there.

    For a failure found during a nested run, `parent` is the crash point and choice of the first
    crash, whose recovered disk the nested run started from.
    """

    crash_point: int
    choice: Choice
    violation: Violation
    parent: tuple[int, Choice] | None = None


@dataclass
class Report:
    crash_points: int = 0
    images: int = 0
    skipped: int = 0  # images not checked because a crash point had more than `limit`
    nested_runs: int = 0
    nested_images: int = 0
    failures: list[Failure] = field(default_factory=list)


def explore(
    workload: Sequence[Write],
    model: PersistenceModel,
    *,
    limit: int = 4096,
    seed: int = 0,
    files: Mapping[str, bytes] | None = None,
    base: Sequence[Write] = (),
) -> Report:
    return explore_run(run_workload(workload, model, files, base), limit=limit, seed=seed)


def explore_run(run: Run, *, limit: int, seed: int) -> Report:
    full = [*run.base, *run.workload]
    keys = sorted({write.key for write in full})
    report = Report()
    for point in crash_points(run):
        report.crash_points += 1
        report.skipped += max(0, total(point.disk) - limit)
        for choice in choices(point.disk, limit, seed * 1_000_003 + point.k):
            report.images += 1
            files = point.disk.crash_image(choice)
            try:
                db = DB.open(SimFS(run.model, files))
            except Exception as error:
                violation: Violation | None = Violation(
                    "I4 recovery succeeds", f"{type(error).__name__}: {error}"
                )
            else:
                state = {key: db.get(key) for key in keys}
                violation = check(full, point.issued, point.synced, state)
            if violation is not None:
                report.failures.append(Failure(point.k, choice, violation))
    return report
