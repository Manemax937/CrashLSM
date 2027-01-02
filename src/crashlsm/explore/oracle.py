"""The reference model and the checker for the consistency contract (docs/CONTRACT.md)."""

from collections.abc import Sequence
from dataclasses import dataclass

from crashlsm.explore.workload import Op, Write, keys_of

type State = dict[bytes, bytes | None]


@dataclass(frozen=True)
class Violation:
    invariant: str
    detail: str


def short(value: bytes) -> str:
    """A value for display: long ones are cut."""
    return repr(value) if len(value) <= 24 else f"{value[:16]!r}... ({len(value)} bytes)"


def reference_state(workload: Sequence[Op], n: int) -> State:
    """State after n operations; flush and compaction do not change it."""
    state: State = dict.fromkeys(keys_of(workload))
    for op in workload[:n]:
        if isinstance(op, Write):
            state[op.key] = op.value
    return state


def check(workload: Sequence[Op], issued: int, synced: int, recovered: State) -> Violation | None:
    """Judge a recovered state.

    `issued` is how many operations had started at the crash. `synced` is the last one that
    was acknowledged as synced. Returns None if the state is allowed.
    """
    for key, value in recovered.items():
        written = {w.value for w in workload if isinstance(w, Write) and w.key == key}
        if value is not None and value not in written:
            return Violation(
                "I3 no phantoms", f"{key!r} holds {short(value)}, which was never written to it"
            )
    matches = [n for n in range(len(workload) + 1) if reference_state(workload, n) == recovered]
    if any(synced <= n <= issued for n in matches):
        return None
    if any(n < synced for n in matches):
        return Violation(
            "I1 durability",
            f"operation {synced} was acknowledged as synced, "
            f"but the state is the one after only {max(n for n in matches if n < synced)}",
        )
    if matches:
        return Violation("I1 durability", f"state from operation {matches[0]}, not yet issued")
    return Violation("I2 no holes", "state matches no prefix of the operations")
