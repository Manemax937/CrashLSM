"""Export an explorer failure as a deterministic, browser-friendly JSON document."""

from collections.abc import Sequence
from typing import Any

from crashlsm.engine.db import DB
from crashlsm.explore.crash_points import Run, crash_points, run_workload
from crashlsm.explore.explorer import Failure
from crashlsm.explore.images import Choice
from crashlsm.explore.oracle import reference_state
from crashlsm.explore.report import describe_choice
from crashlsm.explore.workload import Compact, Flush, Op, Write, keys_of
from crashlsm.vfs.models import PersistenceModel
from crashlsm.vfs.simfs import SECTOR, SimFS

MAX_TRACE_STEPS = 400


def _text(data: bytes | None) -> str | None:
    return None if data is None else data.decode("utf-8", "backslashreplace")


def _operation(op: Op, number: int, trace: tuple[int, int]) -> dict[str, Any]:
    entry: dict[str, Any] = {"n": number, "trace": list(trace), "acked": False}
    if isinstance(op, Write):
        entry.update(
            kind="delete" if op.value is None else "put",
            key=_text(op.key),
            value=_text(op.value),
            sync=op.sync,
            acked=op.sync,
        )
    elif isinstance(op, Flush):
        entry["kind"] = "flush"
    elif isinstance(op, Compact):
        entry["kind"] = "compact"
    return entry


def _trace_entries(run: Run) -> list[dict[str, Any]]:
    labels = {number: name for number, name in enumerate(sorted(run.files))}
    sizes = {number: len(run.files[name]) for number, name in enumerate(sorted(run.files))}
    next_file_id = len(run.files)
    entries: list[dict[str, Any]] = []
    for index, op in enumerate(run.fs.trace):
        entry: dict[str, Any] = {"i": index, "op": op.kind}
        if op.kind == "create":
            labels[next_file_id] = op.name
            sizes[next_file_id] = 0
            entry["file"] = op.name
            next_file_id += 1
        elif op.kind in {"append", "fsync", "truncate"}:
            name = labels.get(op.file, f"file-{op.file}")
            entry["file"] = name
            if op.kind == "append":
                start = sizes.get(op.file, 0)
                end = start + len(op.data)
                entry["bytes"] = len(op.data)
                entry["sectors"] = (
                    list(range(start // SECTOR, (end - 1) // SECTOR + 1)) if end > start else []
                )
                sizes[op.file] = end
            elif op.kind == "truncate":
                old = sizes.get(op.file, 0)
                low, high = min(old, op.size), max(old, op.size)
                entry["size"] = op.size
                entry["sectors"] = (
                    list(range(low // SECTOR, (high - 1) // SECTOR + 1)) if high > low else []
                )
                sizes[op.file] = op.size
        elif op.kind == "rename":
            file = next((fid for fid, name in labels.items() if name == op.name), op.file)
            entry.update(src=op.name, dst=op.dst)
            labels[file] = op.dst
        elif op.kind == "unlink":
            entry["file"] = op.name
        entries.append(entry)
    return entries


def _image_slots(choice: Choice) -> tuple[list[str], list[str]]:
    persisted: list[str] = []
    not_persisted: list[str] = []
    for slot, option in sorted(choice.items()):
        label = f"{slot.kind}[file={slot.file},index={slot.index}]"
        (persisted if option else not_persisted).append(f"{label}={option}")
    return persisted, not_persisted


def failure_to_json(
    failure: Failure,
    workload: Sequence[Op],
    model: PersistenceModel,
    *,
    seed: int = 0,
    bug: str | None = None,
    trace_limit: int = MAX_TRACE_STEPS,
) -> dict[str, Any]:
    """Rebuild and export a direct explorer failure; nested failures need their parent run."""
    if failure.parent is not None:
        raise ValueError("nested failures cannot be exported without the parent run")
    run = run_workload(workload, model)
    if len(run.fs.trace) > trace_limit:
        raise ValueError(
            f"trace has {len(run.fs.trace)} steps; minimize the workload before exporting "
            f"(limit {trace_limit})"
        )
    point = next((point for point in crash_points(run) if point.k == failure.crash_point), None)
    if point is None:
        raise ValueError(f"crash point {failure.crash_point} is not in this workload")

    states = []
    for after in range(len(run.fs.trace) + 1):
        prefix = SimFS.replay(run.fs.trace[:after], model, run.files)
        states.append({"after": after, **prefix.visual_snapshot()})

    selected_files = point.disk.crash_image(failure.choice)
    crashed = point.disk.visual_snapshot(failure.choice)
    lost = point.disk.visual_snapshot(point.disk.nothing_persisted())
    recovered: dict[str, str | None] = {}
    recovery_error: str | None = None
    try:
        db = DB.open(SimFS(model, selected_files))
        recovered = {_text(key) or "": _text(db.get(key)) for key in keys_of(workload)}
    except Exception as error:
        recovery_error = f"{type(error).__name__}: {error}"

    expected_state = reference_state(workload, point.issued)
    expected = {_text(key) or "": _text(value) for key, value in expected_state.items()}
    persisted, not_persisted = _image_slots(failure.choice)
    first_mark = run.marks[0][0] if run.marks else len(run.fs.trace)
    operations: list[dict[str, Any]] = [
        {"n": 0, "kind": "open", "trace": [0, first_mark], "acked": False}
    ]
    operations.extend(
        _operation(op, number, run.marks[number - 1]) for number, op in enumerate(workload, start=1)
    )
    return {
        "version": 1,
        "meta": {
            "bug": bug,
            "model": model.name,
            "seed": seed,
            "workload_seed": seed,
            "engine": f"planted {bug}" if bug else "correct",
            "crash_point": failure.crash_point,
            "choice": describe_choice(failure.choice),
            "trace_hash": run.fs.trace_hash(),
        },
        "operations": operations,
        "trace": _trace_entries(run),
        "states": states,
        "crash": {
            "after": failure.crash_point,
            "persisted": persisted,
            "not_persisted": not_persisted,
            "files": crashed["files"],
            "lost_files": lost["files"],
        },
        "verdict": {
            "invariant": failure.violation.invariant,
            "issued": point.issued,
            "synced": point.synced,
            "recovered": recovered,
            "expected": expected,
            "message": recovery_error or failure.violation.detail,
        },
    }
