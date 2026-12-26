import pytest

from crashlsm.engine import db as db_module
from crashlsm.engine.db import DB
from crashlsm.engine.wal import Record, append_record
from crashlsm.explore.crash_points import crash_points, run_workload
from crashlsm.explore.explorer import explore
from crashlsm.explore.images import choices, total
from crashlsm.explore.oracle import check
from crashlsm.explore.workload import Write, generate
from crashlsm.vfs.interface import VFS, FileId
from crashlsm.vfs.models import ADVERSARIAL, POSIX_WEAK, PersistenceModel
from crashlsm.vfs.simfs import SECTOR, SimFS


def busy_disk() -> SimFS:
    fs = SimFS(files={"f": b""})
    f = fs.open("f")
    for byte in (b"1", b"2", b"3"):
        fs.append(f, byte * SECTOR)
    return fs


def test_small_cases_are_checked_exhaustively() -> None:
    fs = busy_disk()
    assert len(choices(fs, limit=10_000, seed=0)) == total(fs)


def test_big_cases_are_sampled_within_the_limit_and_include_the_extremes() -> None:
    fs = busy_disk()
    picked = choices(fs, limit=20, seed=1)
    assert len(picked) == 20 < total(fs)
    assert fs.nothing_persisted() in picked
    assert fs.everything_persisted() in picked


def test_the_same_seed_picks_the_same_sample() -> None:
    fs = busy_disk()
    assert choices(fs, 20, seed=5) == choices(fs, 20, seed=5)
    assert choices(fs, 20, seed=5) != choices(fs, 20, seed=6)


def test_issued_and_synced_follow_the_trace() -> None:
    workload = [Write(b"a", b"1"), Write(b"b", b"2", sync=True), Write(b"c", b"3")]
    points = list(crash_points(run_workload(workload, POSIX_WEAK)))
    assert (points[0].issued, points[0].synced) == (0, 0)
    assert (points[-1].issued, points[-1].synced) == (3, 2)
    assert all(a.synced <= a.issued for a in points)


def test_skipped_images_are_counted() -> None:
    report = explore(generate(1, 10), POSIX_WEAK, limit=2)
    assert report.skipped > 0
    assert report.images <= 2 * report.crash_points


@pytest.mark.parametrize("model", [POSIX_WEAK, ADVERSARIAL], ids=lambda m: m.name)
def test_random_workloads_pass_on_the_correct_database(model: PersistenceModel) -> None:
    for seed in range(15):
        report = explore(generate(seed, 8), model, limit=200, seed=seed)
        assert report.failures == [], seed


def test_a_failure_can_be_rebuilt_from_its_crash_point_and_choice(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def forgetful(fs: VFS, file: FileId, record: Record, *, sync: bool) -> None:
        append_record(fs, file, record, sync=False)

    monkeypatch.setattr(db_module, "append_record", forgetful)
    workload = generate(3, 8)
    report = explore(workload, POSIX_WEAK)
    assert report.failures
    points = list(crash_points(run_workload(workload, POSIX_WEAK)))
    keys = sorted({write.key for write in workload})
    for failure in report.failures:
        point = points[failure.crash_point]
        db = DB.open(SimFS(POSIX_WEAK, point.disk.crash_image(failure.choice)))
        state = {key: db.get(key) for key in keys}
        assert check(workload, point.issued, point.synced, state) == failure.violation
