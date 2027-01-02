import random

from crashlsm.engine.bugs import planted
from crashlsm.explore.explorer import Report, explore
from crashlsm.explore.workload import generate
from crashlsm.vfs.models import PersistenceModel


def fuzz(
    seed: int,
    rounds: int,
    model: PersistenceModel,
    *,
    writes: int = 12,
    value_size: int = 0,
    bug: str | None = None,
    flushes: bool = False,
    compacts: bool = False,
    limit: int = 128,
) -> Report:
    """Run seeded random workloads and return the combined explorer result."""
    combined = Report()
    rng = random.Random(seed)
    bugs = (bug,) if bug else ()
    for round_number in range(rounds):
        workload_seed = seed * 100003 + round_number
        workload = generate(
            workload_seed,
            rng.randint(max(1, writes // 2), writes),
            value_size=value_size,
            flushes=flushes,
            compacts=compacts,
        )
        with planted(*bugs):
            report = explore(workload, model, limit=limit, seed=rng.randrange(1 << 30))
        combined.crash_points += report.crash_points
        combined.images += report.images
        combined.skipped += report.skipped
        combined.nested_runs += report.nested_runs
        combined.nested_images += report.nested_images
        combined.failures.extend(report.failures)
    return combined
