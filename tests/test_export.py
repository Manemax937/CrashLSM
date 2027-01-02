import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from crashlsm.engine.bugs import planted
from crashlsm.explore.crash_points import crash_points, run_workload
from crashlsm.explore.explorer import explore
from crashlsm.explore.export import failure_to_json
from crashlsm.explore.workload import Op, generate
from crashlsm.vfs.models import POSIX_WEAK


def _failure_document() -> tuple[dict[str, Any], Sequence[Op]]:
    workload = generate(0, 12, flushes=True)
    with planted("M2"):
        report = explore(workload, POSIX_WEAK, limit=128, seed=0)
        document = failure_to_json(report.failures[0], workload, POSIX_WEAK, seed=0, bug="M2")
    return document, workload


def _check_schema(document: Any) -> None:
    assert isinstance(document, dict)
    assert set(document) == {"version", "meta", "operations", "trace", "states", "crash", "verdict"}
    assert document["version"] == 1
    assert set(document["meta"]) == {
        "bug",
        "model",
        "seed",
        "workload_seed",
        "engine",
        "crash_point",
        "choice",
        "trace_hash",
    }
    assert set(document["crash"]) == {
        "after",
        "persisted",
        "not_persisted",
        "files",
        "lost_files",
    }
    assert set(document["verdict"]) == {
        "invariant",
        "issued",
        "synced",
        "recovered",
        "expected",
        "message",
    }
    assert all({"i", "op"} <= set(item) for item in document["trace"])
    assert all({"after", "files"} <= set(item) for item in document["states"])


def test_export_is_deterministic_and_has_the_versioned_shape() -> None:
    first, _workload = _failure_document()
    second, _ = _failure_document()
    assert json.dumps(first, sort_keys=True) == json.dumps(second, sort_keys=True)
    _check_schema(first)
    assert len(first["states"]) == len(first["trace"]) + 1
    creates = {event["file"] for event in first["trace"] if event["op"] == "create"}
    appends = {event["file"] for event in first["trace"] if event["op"] == "append"}
    assert creates <= appends


def test_m2_export_crash_snapshot_matches_the_selected_crash_image() -> None:
    document, workload = _failure_document()
    with planted("M2"):
        run = run_workload(workload, POSIX_WEAK)
        report = explore(workload, POSIX_WEAK, limit=128, seed=0)
    point = next(point for point in crash_points(run) if point.k == document["crash"]["after"])
    choice = report.failures[0].choice
    expected_image = point.disk.crash_image(choice)
    displayed = document["crash"]["files"]
    assert {name: row["size"] for name, row in displayed.items() if row["in_dir"] == "D"} == {
        name: len(data) for name, data in expected_image.items()
    }
    assert document["states"][9]["files"]["MANIFEST"]["in_dir"] == "M"
    assert document["crash"]["files"]["MANIFEST"]["in_dir"] == "L"
    assert (
        document["meta"]["trace_hash"]
        == "f7e4623431f799163169ebd46775a9de64e786b97126d7348f078bde5db7f4cf"
    )


def test_export_refuses_an_oversized_trace() -> None:
    document, workload = _failure_document()
    with planted("M2"):
        report = explore(workload, POSIX_WEAK, limit=128, seed=0)
        try:
            failure_to_json(
                report.failures[0], workload, POSIX_WEAK, seed=0, bug="M2", trace_limit=1
            )
        except ValueError as error:
            assert "minimize" in str(error)
        else:
            raise AssertionError("an oversized trace was exported")
    assert document["trace"]


def test_committed_viewer_examples_match_the_export_schema() -> None:
    examples = Path(__file__).parents[1] / "viewer" / "examples"
    for path in sorted(examples.glob("*.json")):
        _check_schema(json.loads(path.read_text(encoding="utf-8")))
