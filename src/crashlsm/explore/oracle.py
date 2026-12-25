from collections.abc import Sequence
from dataclasses import dataclass

from crashlsm.explore.workload import Write

type State = dict[bytes, bytes | None]


@dataclass(frozen=True)
class Violation:
    invariant: str
    detail: str


def reference_state(workload: Sequence[Write], n: int) -> State:
    state: State = {write.key: None for write in workload}
    for write in workload[:n]:
        state[write.key] = write.value
    return state


def check(
    workload: Sequence[Write], issued: int, synced: int, recovered: State
) -> Violation | None:
    for key, value in recovered.items():
        written = {w.value for w in workload if w.key == key}
        if value is not None and value not in written:
            return Violation(
                "I3 no phantoms", f"{key!r} holds {value!r}, which was never written to it"
            )
    matches = [n for n in range(len(workload) + 1) if reference_state(workload, n) == recovered]
    if any(synced <= n <= issued for n in matches):
        return None
    if any(n < synced for n in matches):
        return Violation(
            "I1 durability",
            f"operations {synced} was acknowledged as synced,"
            f"but the state is the one after only {max(n for n in matches if n < synced)}",
        )

    if matches:
        return Violation("I1 durability", f"state from operation {matches[0]}, not yet issued")
    return Violation("I2 no holes", "state matches no prefix of the operations")
