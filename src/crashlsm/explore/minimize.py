from collections.abc import Callable, Sequence
from dataclasses import dataclass

from crashlsm.explore.images import Choice
from crashlsm.explore.workload import Op, Write
from crashlsm.vfs.simfs import SimFS, Slot


@dataclass(frozen=True)
class MinimizedWorkload:
    workload: tuple[Op, ...]
    shrink_ratio: float


def minimize_workload(
    workload: Sequence[Op],
    predicate: Callable[[Sequence[Op]], bool],
) -> tuple[Op, ...]:
    """Delete whole chunks and then individual operations while the predicate keeps failing."""
    candidate = list(workload)
    chunk = max(1, len(candidate) // 2)
    changed = True
    while changed:
        changed = False
        i = 0
        while i < len(candidate):
            trial = candidate[:i] + candidate[i + chunk :]
            i += chunk
            if len(trial) < len(candidate) and predicate(trial):
                candidate = trial
                changed = True
                i = 0
                chunk = max(1, len(candidate) // 2)
    i = 0
    while i < len(candidate):
        trial = candidate[:i] + candidate[i + 1 :]
        if trial and predicate(trial):
            candidate = trial
        else:
            i += 1
    return tuple(candidate)


def minimize_values(
    workload: Sequence[Op],
    predicate: Callable[[Sequence[Op]], bool],
) -> tuple[Op, ...]:
    """Shorten long write values while the failure remains reproducible."""
    candidate = list(workload)
    for i, op in enumerate(candidate):
        if isinstance(op, Write) and op.value is not None and len(op.value) > 1:
            trial = list(candidate)
            trial[i] = Write(op.key, op.value[: max(1, len(op.value) // 2)], op.sync)
            if predicate(trial):
                candidate = trial
    return tuple(candidate)


def minimize_choice(
    disk: SimFS,
    choice: Choice,
    predicate: Callable[[Choice], bool],
) -> Choice:
    """Set as many persisted slots as possible to zero while preserving the failure."""
    candidate: dict[Slot, int] = dict(choice)
    for slot in sorted(candidate):
        trial = dict(candidate)
        trial[slot] = 0
        if predicate(trial):
            candidate = trial
    return candidate


def minimize(
    workload: Sequence[Op],
    predicate: Callable[[Sequence[Op]], bool],
) -> MinimizedWorkload:
    before = len(workload)
    result = minimize_workload(workload, predicate)
    ratio = len(result) / before if before else 1.0
    return MinimizedWorkload(result, ratio)
