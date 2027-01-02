"""Health check: finds files that are missing, out of date, or pasted wrongly.

    python scripts/check_setup.py

Run it from the repo root after every piece. It changes nothing.
Current as of: Step 4, piece 3.
"""

import ast
import importlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

EXPECTED_TESTS = 137

# file -> text it must contain (proves it is the current version)
MUST_HAVE = {
    "src/crashlsm/vfs/interface.py": "class VFS",
    "src/crashlsm/vfs/models.py": "ADVERSARIAL",
    "src/crashlsm/vfs/simfs.py": "def crash_image",
    "src/crashlsm/engine/wal.py": 'bugs.active("N2")',
    "src/crashlsm/engine/memtable.py": "class Memtable",
    "src/crashlsm/engine/sstable.py": "def read_table",
    "src/crashlsm/engine/manifest.py": "def write_manifest",
    "src/crashlsm/engine/bugs.py": '"M3"',
    "src/crashlsm/engine/db.py": "def flush",
    "src/crashlsm/explore/workload.py": "class Flush",
    "src/crashlsm/explore/oracle.py": "def short",
    "src/crashlsm/explore/crash_points.py": "def crash_points",
    "src/crashlsm/explore/images.py": "def choices",
    "src/crashlsm/explore/explorer.py": "def explore_run",
    "src/crashlsm/explore/nested.py": "def explore_nested",
    "src/crashlsm/explore/report.py": "def format_report",
    "scripts/explore.py": '"--nested"',
    "tests/test_mutants.py": "def test_planted_bug_is_caught",
    "tests/test_nested.py": "def test_leaving_the_damaged_tail_breaks_i6",
    "tests/test_flush.py": "def test_the_correct_engine_passes_with_flushes",
    "tests/test_compact.py": "def test_compaction_keeps_live_values",
    "src/crashlsm/explore/fuzz.py": "def fuzz",
    "src/crashlsm/explore/minimize.py": "def minimize",
    "src/crashlsm/explore/timeline.py": "def timeline",
    "src/crashlsm/explore/export.py": "def failure_to_json",
    "viewer/index.html": "Crash viewer",
    "viewer/viewer.css": ".timeline",
    "viewer/viewer.js": "renderDisk",
    "tests/test_export.py": "def test_export_is_deterministic",
    "scripts/update_viewer_examples.py": "def example",
    "tests/test_manifest.py": "def test_planted_m2_is_not_durable_when_the_call_returns",
    "tests/test_sstable.py": "def test_changing_any_single_byte_is_detected",
    "docs/FLUSH.md": "Why step 4 has no directory sync",
}

# file -> text it must NOT contain (proves an old version is gone)
MUST_NOT_HAVE = {
    "scripts/explore.py": "plant-m1",
    "src/crashlsm/explore/report.py": "def explore(",
}

problems: list[str] = []


def problem(where: str, what: str, fix: str) -> None:
    problems.append(f"PROBLEM  {where}\n         {what}\n         fix: {fix}")


def module_name(path: Path) -> str:
    return ".".join(path.relative_to(ROOT / "src").with_suffix("").parts).removesuffix(".__init__")


REPLACE = "replace the whole file with the version in the latest README"

for name, marker in MUST_HAVE.items():
    path = ROOT / name
    if not path.exists():
        problem(name, "file is missing", "create it with the version in the README")
    elif marker not in path.read_text(encoding="utf-8"):
        problem(name, f"looks out of date (does not contain {marker})", REPLACE)

for name, banned in MUST_NOT_HAVE.items():
    path = ROOT / name
    if path.exists() and banned in path.read_text(encoding="utf-8"):
        problem(
            name, f"contains {banned}, which belongs to an old version or another file", REPLACE
        )

for path in sorted(
    [*ROOT.glob("src/**/*.py"), *ROOT.glob("scripts/*.py"), *ROOT.glob("tests/*.py")]
):
    shown = str(path.relative_to(ROOT)).replace("\\", "/")
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError as error:
        problem(shown, f"syntax error on line {error.lineno}: {error.msg}", "re-paste the file")
        continue
    if (ROOT / "src") in path.parents:
        own = module_name(path)
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module == own:
                problem(
                    shown, f"line {node.lineno} imports the file from itself", "delete that line"
                )

if not problems:
    for path in sorted(ROOT.glob("src/crashlsm/**/*.py")):
        try:
            importlib.import_module(module_name(path))
        except Exception as error:
            problem(
                str(path.relative_to(ROOT)),
                f"cannot be imported: {error!r}",
                "see TROUBLESHOOTING.md",
            )

if not problems:
    run = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    found = re.search(r"(\d+) tests? collected", run.stdout)
    count = int(found.group(1)) if found else 0
    if count != EXPECTED_TESTS:
        problem(
            "tests/",
            f"{count} tests found, expected {EXPECTED_TESTS}",
            "run pytest --collect-only -q and compare the counts per file with the README",
        )

if problems:
    print("\n\n".join(problems))
    print(f"\n{len(problems)} problem(s) found.")
    raise SystemExit(1)
print("OK: every file is present, current, and imports cleanly.")
print(f"    {EXPECTED_TESTS} tests found. Now run: ruff check . && mypy && pytest -q")
