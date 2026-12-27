"""Turn an explorer Report into text a person can read."""

from crashlsm.explore.explorer import Report
from crashlsm.explore.images import Choice


def describe_choice(choice: Choice) -> str:
    """Say what persisted. Option 0 is 'nothing new', the highest option is 'the newest'."""
    parts = []
    for slot, option in choice.items():
        match slot.kind:
            case "names":
                parts.append(f"names={option}")
            case "name":
                parts.append(f"name[{slot.index}]={option}")
            case "size":
                parts.append(f"size[file {slot.file}]={option}")
            case _:
                parts.append(f"sector[file {slot.file}, #{slot.index}]={option}")
    return ", ".join(parts) or "(nothing to decide)"


def format_report(
    report: Report, *, model: str, seed: int, writes: int, limit: int, show: int = 3
) -> str:
    lines = [
        f"CrashLSM explore  model={model}  seed={seed}  writes={writes}  limit={limit}",
        f"  crash points   : {report.crash_points}",
        f"  images checked : {report.images}",
        f"  images skipped : {report.skipped}"
        + ("" if report.skipped else "  (every image at every crash point was checked)"),
        f"  violations     : {len(report.failures)}",
    ]
    if report.nested_runs:
        lines.insert(
            4,
            f"  nested         : {report.nested_runs} recoveries re-crashed, "
            f"{report.nested_images} more images",
        )
    for number, failure in enumerate(report.failures[:show], start=1):
        lines += [
            f"  {number}. crash point {failure.crash_point}: {failure.violation.invariant}",
            f"     {failure.violation.detail}",
            f"     persisted: {describe_choice(failure.choice)}",
        ]
        if failure.parent is not None:
            point, choice = failure.parent
            lines.append(
                f"     after a first crash at point {point} (persisted: {describe_choice(choice)})"
            )
    if len(report.failures) > show:
        lines.append(f"  ... and {len(report.failures) - show} more")
    if report.failures:
        lines.append("RESULT: FAIL")
    elif report.skipped:
        lines.append("RESULT: no violations in the images checked (some were skipped)")
    else:
        lines.append("RESULT: no violations within these bounds")
    return "\n".join(lines)
