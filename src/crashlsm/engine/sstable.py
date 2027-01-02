"""Sorted, immutable tables on disk (SSTables).

Layout of a table file:

    data    entries in key order: key_length u32, value_length u32, key, value
            (a value_length of 0xFFFFFFFF marks a deleted key, a tombstone)
    index   a count u32, then every 16th entry as: key_length u32, offset u64, key
    footer  index_offset u64, entry_count u32, magic u32, crc u32
            (crc covers every byte of the file before the crc field)
"""

import bisect
import struct
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from zlib import crc32

from crashlsm.engine import bugs
from crashlsm.vfs.interface import VFS, FileId

INDEX_EVERY = 16
MAGIC = 0x53535431
TOMBSTONE = 0xFFFFFFFF
_ENTRY = struct.Struct("<II")
_INDEX_ENTRY = struct.Struct("<IQ")
_FOOTER = struct.Struct("<QIII")

type Items = Sequence[tuple[bytes, bytes | None]]


class CorruptTable(Exception):
    """The file is not a whole, intact table."""


@dataclass(frozen=True)
class Hit:
    """A key found in a table. `value` is None if the table records it as deleted."""

    value: bytes | None


def table_name(number: int) -> str:
    return f"sst-{number:06d}.sst"


def encode_table(items: Items) -> bytes:
    keys = [key for key, _ in items]
    if keys != sorted(set(keys)):
        raise ValueError("table keys must be sorted and unique")
    data = bytearray()
    index: list[tuple[bytes, int]] = []
    for position, (key, value) in enumerate(items):
        if position % INDEX_EVERY == 0:
            index.append((key, len(data)))
        length = TOMBSTONE if value is None else len(value)
        data += _ENTRY.pack(len(key), length) + key + (value or b"")
    index_offset = len(data)
    data += struct.pack("<I", len(index))
    for key, offset in index:
        data += _INDEX_ENTRY.pack(len(key), offset) + key
    prefix = struct.pack("<QII", index_offset, len(items), MAGIC)
    crc = crc32(bytes(data) + prefix)
    return bytes(data) + prefix + struct.pack("<I", crc)


def write_table(fs: VFS, name: str, items: Items) -> None:
    """Write a table. When this returns, the file and its name are both durable."""
    file = fs.create(name)
    fs.append(file, encode_table(items))
    if not bugs.active("M6"):  # planted bug M6: the table's contents are never synced
        fs.fsync(file)
    fs.fsync_dir()


def _scan(block: bytes) -> Iterator[tuple[bytes, bytes | None]]:
    offset = 0
    while offset < len(block):
        key_length, value_length = _ENTRY.unpack_from(block, offset)
        offset += _ENTRY.size
        key = block[offset : offset + key_length]
        offset += key_length
        if value_length == TOMBSTONE:
            yield key, None
        else:
            yield key, block[offset : offset + value_length]
            offset += value_length


class Table:
    def __init__(
        self, fs: VFS, file: FileId, index: list[tuple[bytes, int]], data_end: int, count: int
    ) -> None:
        self._fs = fs
        self._file = file
        self._index = index
        self._keys = [key for key, _ in index]
        self._data_end = data_end
        self.count = count

    def lookup(self, key: bytes) -> Hit | None:
        """Find a key by reading only the block the index points to."""
        block_number = bisect.bisect_right(self._keys, key) - 1
        if block_number < 0:
            return None
        start = self._index[block_number][1]
        last = block_number + 1 == len(self._index)
        end = self._data_end if last else self._index[block_number + 1][1]
        for found, value in _scan(self._fs.pread(self._file, start, end - start)):
            if found == key:
                return Hit(value)
        return None

    def items(self) -> list[tuple[bytes, bytes | None]]:
        return list(_scan(self._fs.pread(self._file, 0, self._data_end)))


def read_table(fs: VFS, name: str) -> Table:
    """Open a table, checking the whole file against its checksum first."""
    file = fs.open(name)
    data = fs.pread(file, 0, fs.size(file))
    if len(data) < _FOOTER.size:
        raise CorruptTable(f"{name}: too short to hold a footer")
    index_offset, count, magic, crc = _FOOTER.unpack(data[-_FOOTER.size :])
    if magic != MAGIC:
        raise CorruptTable(f"{name}: bad magic number")
    if crc32(data[:-4]) != crc:
        raise CorruptTable(f"{name}: checksum mismatch")
    try:
        index = _read_index(data[index_offset : len(data) - _FOOTER.size])
    except (struct.error, IndexError) as error:
        raise CorruptTable(f"{name}: unreadable index") from error
    return Table(fs, file, index, index_offset, count)


def _read_index(block: bytes) -> list[tuple[bytes, int]]:
    (entries,) = struct.unpack_from("<I", block)
    offset = 4
    index = []
    for _ in range(entries):
        key_length, data_offset = _INDEX_ENTRY.unpack_from(block, offset)
        offset += _INDEX_ENTRY.size
        index.append((block[offset : offset + key_length], data_offset))
        offset += key_length
    return index
