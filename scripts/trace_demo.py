"""Print what the database, its log and the disk look like after each step.

Run from the repo root:  python scripts/trace_demo.py
"""

from crashlsm.engine.db import DB
from crashlsm.engine.manifest import wal_name
from crashlsm.engine.wal import BadRecord, decode
from crashlsm.vfs.simfs import SimFS, Slot

WAL_NAME = wal_name(1)


def show_log(data: bytes) -> str:
    """Decode log bytes into readable records."""
    parts: list[str] = []
    offset = 0
    while offset < len(data):
        try:
            record, offset = decode(data, offset)
        except BadRecord:
            parts.append(f"<{len(data) - offset} unreadable bytes>")
            break
        what = "DEL" if record.value is None else "put"
        value = "" if record.value is None else "=" + record.value.decode()
        parts.append(f"#{record.seq} {what} {record.key.decode()}{value}")
    return " | ".join(parts) or "(empty)"


def show_memtable(db: DB) -> str:
    items = db._memtable.items()
    return "  ".join(f"{k.decode()}={'TOMBSTONE' if v is None else v.decode()}" for k, v in items)


def show(title: str, db: DB, fs: SimFS) -> None:
    ram = fs.pread(fs.open(WAL_NAME), 0, fs.size(fs.open(WAL_NAME)))
    disk = fs.crash_image(fs.nothing_persisted())[WAL_NAME]
    print(f"\n{title}")
    print(f"   memtable    : {show_memtable(db) or '(empty)'}")
    print(f"   log, in RAM : {show_log(ram)}")
    print(f"   log, SAFE   : {show_log(disk)}")
    print(f"   next seq    : {db._next_seq}")


print("SCENARIO A: the worst crash (nothing unsynced survives)")
fs = SimFS()
db = DB.open(fs)
show("1. open an empty database", db, fs)
db.put(b"a", b"1")
show("2. put a=1            (not synced)", db, fs)
db.put(b"b", b"2", sync=True)
show("3. put b=2            (SYNCED)", db, fs)
db.delete(b"a")
show("4. delete a           (not synced)", db, fs)
db.put(b"c", b"3")
show("5. put c=3            (not synced)", db, fs)
print(f"\n6. get(a) -> {db.get(b'a')},  get(b) -> {db.get(b'b')},  get(c) -> {db.get(b'c')}")

print("\n*** POWER CUT: keep only the SAFE log ***")
crashed = SimFS(files=fs.crash_image(fs.nothing_persisted()))
db2 = DB.open(crashed)
show("7. restart and recover", db2, crashed)
print(f"   get(a) -> {db2.get(b'a')},  get(b) -> {db2.get(b'b')},  get(c) -> {db2.get(b'c')}")

print("\n\nSCENARIO B: a torn write (record #4 half-saved)")
log = fs.open(WAL_NAME)
choice = fs.everything_persisted()
choice[Slot("sector", log, 0)] -= 1  # the size says #4 exists, the data stops after #3
torn = SimFS(files=fs.crash_image(choice))
print(f"   log on this disk: {show_log(torn.crash_image(torn.nothing_persisted())[WAL_NAME])}")
db3 = DB.open(torn)
show("8. restart: recovery cuts the log at the damage", db3, torn)
db3.put(b"d", b"4")
show("9. put d=4 after recovery", db3, torn)
