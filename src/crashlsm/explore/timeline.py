from collections.abc import Sequence

from crashlsm.explore.explorer import Failure
from crashlsm.explore.report import describe_choice
from crashlsm.explore.workload import Compact, Flush, Op, Write
from crashlsm.vfs.simfs import SimFS


def format_timeline(
    workload: Sequence[Op],
    run_fs: SimFS | None,
    failure: Failure,
) -> str:
    lines: list[str] = []
    for number, op in enumerate(workload, start=1):
        if isinstance(op, Write):
            value = "delete" if op.value is None else op.value.decode("ascii", "backslashreplace")
            suffix = " (sync)" if op.sync else ""
            lines.append(f"op {number:<3} put/delete k={op.key!r} v={value}{suffix}")
        elif isinstance(op, Flush):
            lines.append(f"op {number:<3} flush")
        elif isinstance(op, Compact):
            lines.append(f"op {number:<3} compact")
    lines.append(f"crash at disk operation: {failure.crash_point}")
    lines.append(f"persisted: {describe_choice(failure.choice)}")
    lines.append(f"violated: {failure.violation.invariant}: {failure.violation.detail}")
    if run_fs is not None:
        lines.append(f"trace hashes: {run_fs.trace_hash()}")
    return "\n".join(lines)


def timeline(
    workload: Sequence[Op],
    run_fs: SimFS | None,
    failure: Failure,
) -> str:
    return format_timeline(workload, run_fs, failure)
