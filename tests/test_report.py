import subprocess
import sys
from pathlib import Path

from crashlsm.explore.explorer import explore
from crashlsm.explore.report import describe_choice, format_report
from crashlsm.explore.workload import generate
from crashlsm.vfs.models import POSIX_WEAK
from crashlsm.vfs.simfs import SimFS

SCRIPT = Path(__file__).parent.parent / "scripts" / "explore.py"


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], capture_output=True, text=True, check=False
    )


def test_clean_report_states_its_bounds() -> None:
    report = explore(generate(1, 6), POSIX_WEAK)
    text = format_report(report, model="posix-weak", seed=1, writes=6, limit=4096)
    assert "violations     : 0" in text
    assert "within these bounds" in text


def test_report_warns_when_images_were_skipped() -> None:
    report = explore(generate(1, 10), POSIX_WEAK, limit=2)
    text = format_report(report, model="posix-weak", seed=1, writes=10, limit=2)
    assert "some were skipped" in text


def test_choice_is_described() -> None:
    fs = SimFS(files={"f": b""})
    fs.append(fs.open("f"), b"abc")
    assert "size[file 0]=1" in describe_choice(fs.everything_persisted())
    assert describe_choice({}) == "(nothing to decide)"


def test_script_passes_on_the_correct_database() -> None:
    result = run_script("--seed", "2", "--writes", "8")
    assert result.returncode == 0
    assert "RESULT: no violations" in result.stdout


def test_script_fails_with_the_planted_bug() -> None:
    result = run_script("--seed", "2", "--writes", "8", "--bug", "M1")
    assert result.returncode == 1
    assert "I1 durability" in result.stdout
    assert (
        run_script("--seed", "2", "--writes", "8", "--bug", "M1", "--model", "strict").returncode
        == 0
    )


def test_script_reports_nested_crashes() -> None:
    result = run_script("--seed", "2", "--writes", "8", "--nested")
    assert result.returncode == 0
    assert "recoveries re-crashed" in result.stdout
    failing = run_script("--seed", "2", "--writes", "8", "--nested", "--bug", "N1")
    assert failing.returncode == 1
    assert "I6 usable after recovery" in failing.stdout
    assert "after a first crash at point" in failing.stdout
