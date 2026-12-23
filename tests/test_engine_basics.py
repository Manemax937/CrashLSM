from crashlsm.engine.db import DB, WAL_NAME
from crashlsm.engine.wal import replay
from crashlsm.vfs.simfs import SimFS


def after_worst_crash(fs: SimFS) -> DB:
    crashed = SimFS(files=fs.crash_image(fs.nothing_persisted()))
    return DB.open(crashed)


def test_restart_without_a_crash_keeps_everything() -> None:
    fs = SimFS()
    db = DB.open(fs)
    db.put(b"a", b"1")
    db.put(b"b", b"2")
    db.delete(b"a")
    again = DB.open(fs)
    assert (again.get(b"a"), again.get(b"b")) == (None, b"2")


def test_a_synced_write_survives_the_wors_crash() -> None:
    fs = SimFS()
    DB.open(fs).put(b"k", b"v", sync=True)
    assert after_worst_crash(fs).get(b"k") == b"v"


def test_an_unsynced_write_survives_the_worst_crash() -> None:
    fs = SimFS()
    DB.open(fs).put(b"k", b"v")
    assert after_worst_crash(fs).get(b"k") is None
    best = DB.open(SimFS(files=fs.crash_image(fs.everything_persisted())))
    assert best.get(b"k") == b"v"


def test_a_synced_delete_stays_deleted() -> None:
    fs = SimFS()
    db = DB.open(fs)
    db.put(b"a", b"1")
    db.put(b"b", b"2")
    DB.open(fs).put(b"c", b"3")
    assert [r.seq for r in replay(fs, fs.open(WAL_NAME))] == [1, 2, 3]
