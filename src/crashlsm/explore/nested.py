"""Crash during recovery (I5) and keep using the database after recovery (I6).

For some of the disks a first crash can leave, recover, then start a second run from that
recovered disk. The recovered state counts as already durable (it is the `base`). The second run
opens the database again, so a crash during that recovery must give the same state (I5), and
follow-up writes must survive further crashes like any others (I6).
"""

import random
from collections.abc import Sequence
from dataclasses import replace

from crashlsm.engine.db import DB
from crashlsm.explore.crash_points import crash_points, run_workload
from crashlsm.explore.explorer import Report, explore_run
from crashlsm.explore.images import choices
from crashlsm.explore.oracle import Violation
from crashlsm.explore.workload import Op, Write, from_keys, keys_of
from crashlsm.vfs.models import PersistenceModel
from crashlsm.vfs.simfs import SimFS


def relabel(violation: Violation, *, during_recovery: bool) -> Violation:
    """Name a nested failure by what it means.

    During recovery any change to the state breaks I5, whatever the oracle called it, because the
    oracle only knows the recovered state. After recovery, a lost or reordered write breaks I6.
    """
    if violation.invariant.startswith("I4"):
        return violation
    if during_recovery:
        return Violation("I5 idempotent recovery", violation.detail)
    if violation.invariant.startswith(("I1", "I2")):
        return Violation("I6 usable after recovery", violation.detail)
    return violation


def explore_nested(
    workload: Sequence[Op],
    model: PersistenceModel,
    *,
    limit: int = 4096,
    seed: int = 0,
    per_point: int = 3,
    nested_limit: int = 64,
    followup: int = 3,
    value_size: int = 0,
    flushes: bool = False,
    compacts: bool = False,
) -> Report:
    """Explore the workload, then nest on `per_point` sampled disks at every crash point."""
    run = run_workload(workload, model)
    report = explore_run(run, limit=limit, seed=seed)
    keys = keys_of(workload)
    rng = random.Random(seed)
    for point in crash_points(run):
        picks = choices(point.disk, limit, seed * 1_000_003 + point.k)
        for choice in rng.sample(picks, min(per_point, len(picks))):
            files = point.disk.crash_image(choice)
            try:
                db = DB.open(SimFS(model, files))
            except Exception:
                continue  # already reported as I4 by the first exploration
            recovered = {key: db.get(key) for key in keys}
            base = [Write(key, value, sync=True) for key, value in recovered.items()]
            seed2 = seed * 1_000_003 + point.k
            more = from_keys(
                seed2,
                followup,
                keys,
                value_size,
                prefix="w",
                flushes=flushes,
                compacts=compacts,
            )
            nested = run_workload(more, model, files, base)
            during_open = nested.marks[0][0]  # trace length once recovery has finished
            sub = explore_run(nested, limit=nested_limit, seed=seed2)
            report.nested_runs += 1
            report.nested_images += sub.images
            report.skipped += sub.skipped
            for failure in sub.failures:
                violation = relabel(
                    failure.violation, during_recovery=failure.crash_point <= during_open
                )
                report.failures.append(
                    replace(failure, violation=violation, parent=(point.k, choice))
                )
    return report
