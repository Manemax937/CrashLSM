from dataclasses import dataclass

from crashlsm.engine.bugs import KNOWN, planted
from crashlsm.explore.explorer import Report, explore
from crashlsm.explore.nested import explore_nested
from crashlsm.explore.workload import generate
from crashlsm.vfs.models import POSIX_WEAK, STRICT, PersistenceModel


@dataclass(frozen=True)
class MutationResult:
    bug: str
    description: str
    posix_caught: bool
    strict_caught: bool
    invariant: str
    crash_point: int | None
    images: int
    posix_report: Report
    strict_report: Report


CONFIG = {
    "M1": (0, False, False, False),
    "M2": (0, True, False, False),
    "M3": (0, False, False, False),
    "M4": (300, False, False, False),
    "M5": (700, False, False, False),
    "M6": (0, True, False, False),
    "M7": (300, True, True, False),
    "M8": (0, True, False, True),
    "N1": (0, True, False, True),
    "N2": (0, True, False, True),
}


def _run(bug: str, model: PersistenceModel, *, tiny: bool) -> Report:
    size, flushes, compacts, nested = CONFIG[bug]
    length = 8 if tiny else 12
    limit = 64 if tiny else 256
    workload = generate(
        1,
        length,
        value_size=size,
        flushes=flushes,
        compacts=compacts,
    )
    with planted(bug):
        if nested:
            return explore_nested(
                workload,
                model,
                limit=limit,
                nested_limit=32,
                seed=1,
                value_size=size,
                flushes=flushes,
                compacts=compacts,
            )
        return explore(workload, model, limit=limit, seed=1)


def run_mutation_report(*, tiny: bool = False) -> list[MutationResult]:
    results: list[MutationResult] = []
    for bug in sorted(KNOWN):
        posix = _run(bug, POSIX_WEAK, tiny=tiny)
        strict = _run(bug, STRICT, tiny=tiny)
        failure = posix.failures[0] if posix.failures else None
        results.append(
            MutationResult(
                bug,
                KNOWN[bug],
                bool(posix.failures),
                bool(strict.failures),
                failure.violation.invariant if failure else "",
                failure.crash_point if failure else None,
                posix.images,
                posix,
                strict,
            )
        )
    return results
