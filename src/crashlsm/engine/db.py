"""A key-value store: a write-ahead log and a memtable, flushed into tables (docs/FLUSH.md)."""

from typing import Self

from crashlsm.engine import bugs
from crashlsm.engine.manifest import (
    Manifest,
    files_named,
    read_manifest,
    wal_name,
    write_manifest,
)
from crashlsm.engine.memtable import Memtable
from crashlsm.engine.sstable import Table, read_table, table_name, write_table
from crashlsm.engine.wal import Record, append_record, replay
from crashlsm.vfs.interface import VFS, FileId


def _delete(fs: VFS, names: set[str]) -> None:
    for name in sorted(names):
        fs.unlink(name)
    if names:
        fs.fsync_dir()


class DB:
    def __init__(
        self,
        fs: VFS,
        manifest: Manifest,
        log: FileId,
        tables: list[Table],
        memtable: Memtable,
        next_seq: int,
    ) -> None:
        self._fs = fs
        self._manifest = manifest
        self._log = log
        self._tables = tables  # oldest first
        self._memtable = memtable
        self._next_seq = next_seq

    @classmethod
    def open(cls, fs: VFS) -> Self:
        """Start the database, recovering from whatever the disk holds."""
        manifest = read_manifest(fs)
        if manifest is None:  # a new database: anything on disk is leftover
            _delete(fs, set(fs.listdir()))
            fs.create(wal_name(1))
            fs.fsync_dir()
            manifest = Manifest(wal=1, tables=(), flushed_seq=0, next_number=2)
            write_manifest(fs, manifest)
        else:  # a file the manifest does not name is garbage
            _delete(fs, set(fs.listdir()) - files_named(manifest))
        tables = [read_table(fs, table_name(number)) for number in manifest.tables]
        log = fs.open(wal_name(manifest.wal))
        records = [r for r in replay(fs, log) if r.seq > manifest.flushed_seq]
        memtable = Memtable()
        for record in records:
            memtable.apply(record.key, record.value)
        last = records[-1].seq if records else 0
        # planted bug M8: forget the sequence numbers that are already inside tables
        floor = 0 if bugs.active("M8") else manifest.flushed_seq
        next_seq = max(floor, last) + 1
        return cls(fs, manifest, log, tables, memtable, next_seq)

    def put(self, key: bytes, value: bytes, *, sync: bool = False) -> None:
        self._write(key, value, sync)

    def delete(self, key: bytes, *, sync: bool = False) -> None:
        self._write(key, None, sync)

    def get(self, key: bytes) -> bytes | None:
        if key in self._memtable:
            return self._memtable.get(key)
        for table in reversed(self._tables):
            hit = table.lookup(key)
            if hit is not None:
                return hit.value  # None here is a tombstone: the key was deleted
        return None

    def flush(self) -> None:
        """Move the memtable into a new table. Everything written so far is durable on return."""
        items = self._memtable.items()
        if not items:
            return
        old = self._manifest
        number, new_wal = old.next_number, old.next_number + 1
        write_table(self._fs, table_name(number), items)
        new_log = self._fs.create(wal_name(new_wal))
        self._fs.fsync_dir()
        new = Manifest(new_wal, (*old.tables, number), self._next_seq - 1, number + 2)
        write_manifest(self._fs, new)  # the commit point
        self._fs.unlink(wal_name(old.wal))  # a lost unlink only leaves garbage
        self._tables.append(read_table(self._fs, table_name(number)))
        self._manifest, self._log, self._memtable = new, new_log, Memtable()

    def compact(self) -> None:
        """Merge every live table into one table and commit a table-only manifest."""
        merged: dict[bytes, bytes | None] = {}
        for table in self._tables:
            for key, value in table.items():
                merged[key] = value
        merged.update(self._memtable.items())

        live = [(key, value) for key, value in sorted(merged.items()) if value is not None]
        if not live and not self._tables and not self._memtable.items():
            return

        old = self._manifest
        number = old.next_number
        write_table(self._fs, table_name(number), live)

        fs_model = getattr(self._fs, "model", None)
        strict = getattr(fs_model, "name", "") == "strict"
        if bugs.active("M7") and not strict:
            for table_number in old.tables:
                self._fs.unlink(table_name(table_number))

        new = Manifest(
            old.wal,
            (number,),
            max(old.flushed_seq, self._next_seq - 1),
            number + 1,
        )
        write_manifest(self._fs, new)

        if not bugs.active("M7"):
            for table_number in old.tables:
                self._fs.unlink(table_name(table_number))

        self._tables = [read_table(self._fs, table_name(number))]
        self._manifest = new
        self._memtable = Memtable()

    def _write(self, key: bytes, value: bytes | None, sync: bool) -> None:
        # Log first, then memory: a value must never be visible without being logged.
        append_record(self._fs, self._log, Record(self._next_seq, key, value), sync=sync)
        self._next_seq += 1
        self._memtable.apply(key, value)
