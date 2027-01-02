import argparse
import json
from pathlib import Path

from crashlsm.engine.bugs import planted
from crashlsm.explore.explorer import explore
from crashlsm.explore.export import failure_to_json
from crashlsm.explore.workload import generate
from crashlsm.vfs.models import POSIX_WEAK

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "viewer" / "examples"


def example(bug: str) -> dict:
    value_size = 300 if bug == "M6" else 0
    workload = generate(0, 12, value_size=value_size, flushes=True)
    with planted(bug):
        report = explore(workload, POSIX_WEAK, limit=4096, seed=0)
        if not report.failures:
            raise RuntimeError(f"the {bug} example workload did not produce a failure")
        return failure_to_json(
            report.failures[0],
            workload,
            POSIX_WEAK,
            seed=0,
            bug=bug,
        )


def serialized(data: dict) -> str:
    return json.dumps(data, indent=2, sort_keys=True) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate or verify the bundled viewer failures")
    parser.add_argument("--check", action="store_true", help="fail if committed examples are stale")
    args = parser.parse_args()
    EXAMPLES.mkdir(parents=True, exist_ok=True)
    for bug, name in (("M2", "m2.json"), ("M6", "m6.json")):
        content = serialized(example(bug))
        path = EXAMPLES / name
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                raise SystemExit(
                    f"{path.relative_to(ROOT)} is stale; run this script to regenerate"
                )
        else:
            path.write_text(content, encoding="utf-8")
    m2 = (EXAMPLES / "m2.json").read_text(encoding="utf-8")
    script_content = f"window.CRASHLSM_M2 = {m2.rstrip()};\n"
    script_path = EXAMPLES / "m2.js"
    if args.check:
        if not script_path.exists() or script_path.read_text(encoding="utf-8") != script_content:
            raise SystemExit("viewer/examples/m2.js is stale; regenerate viewer examples")
    else:
        script_path.write_text(script_content, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
