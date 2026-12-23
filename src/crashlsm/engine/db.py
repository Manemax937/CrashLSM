from typing import Self

from crashlsm.engine.memtable import Memtable
from crashlsm.engine.wal import Record, append_record, open_log, replay
from crashlsm.vfs.interface import VFS, FileId

WAL_NAME = "wal"


class DB:
    def __init__(self, fs: VFS, log: FileId, memtable: Memtable, next_seq: int) -> None:
        self._fs = fs
        self._log = log
        self._memtable = memtable
        self._next_seq = next_seq

    @classmethod
    def open(cls, fs: VFS) -> Self:
        log = open_log(fs, WAL_NAME)
        memtable = Memtable()
        next_seq = 1
        for record in replay(fs, log):
            memtable.apply(record.key, record.value)
            next_seq = record.seq + 1
        return cls(fs, log, memtable, next_seq)

    def put(self, key: bytes, value: bytes, *, sync: bool = False) -> None:
        self._write(key, value, sync)

    def delete(self, key: bytes, *, sync: bool = False) -> None:
        self._write(key, None, sync)

    def get(self, key: bytes) -> bytes | None:
        return self._memtable.get(key)

    def _write(self, key: bytes, value: bytes | None, sync: bool) -> None:
        append_record(self._fs, self._log, Record(self._next_seq, key, value), sync=sync)
        self._next_seq += 1
        self._memtable.apply(key, value)
