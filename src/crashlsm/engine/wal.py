"""Write-ahead log record format.

Layout: header_crc u32, length u32, seq u64, payload_crc u32, then the payload.
header_crc covers length, seq and payload_crc. length is the payload's length.
The payload is kind u8, key_length u32, key, value.
"""

import struct
import zlib
from dataclasses import dataclass

from crashlsm.engine import bugs
from crashlsm.vfs.interface import VFS, FileId

_CRC = struct.Struct("<I")
_FIELDS = struct.Struct("<IQI")  # length, seq, payload crc
_PAYLOAD = struct.Struct("<BI")  # kind, key length
HEADER_SIZE = _CRC.size + _FIELDS.size
_PUT, _DELETE = 1, 2


@dataclass(frozen=True)
class Record:
    seq: int
    key: bytes
    value: bytes | None  # None means delete


class BadRecord(Exception):
    """The bytes at this offset are not a whole, intact record.

    `end` is where the next record would start, or None if the header can't be trusted.
    """

    def __init__(self, reason: str, end: int | None = None) -> None:
        super().__init__(reason)
        self.end = end


def encode(record: Record) -> bytes:
    kind = _DELETE if record.value is None else _PUT
    payload = _PAYLOAD.pack(kind, len(record.key)) + record.key + (record.value or b"")
    fields = _FIELDS.pack(len(payload), record.seq, zlib.crc32(payload))
    return _CRC.pack(zlib.crc32(fields)) + fields + payload


def decode(data: bytes, offset: int) -> tuple[Record, int]:
    """Return the record at `offset` and the offset just after it."""
    start = offset + HEADER_SIZE
    if start > len(data):
        raise BadRecord("incomplete header")
    fields = data[offset + _CRC.size : start]
    if _CRC.unpack_from(data, offset)[0] != zlib.crc32(fields):
        raise BadRecord("header checksum mismatch")
    length, seq, crc = _FIELDS.unpack(fields)
    end = start + length
    if end > len(data):
        raise BadRecord("incomplete payload")
    payload = data[start:end]
    if zlib.crc32(payload) != crc and not bugs.active("M4"):
        raise BadRecord("payload checksum mismatch", end)
    if length < _PAYLOAD.size:
        raise BadRecord("payload too short", end)
    kind, key_length = _PAYLOAD.unpack_from(payload)
    key_end = _PAYLOAD.size + key_length
    if kind not in (_PUT, _DELETE) or key_end > length:
        raise BadRecord("malformed payload", end)
    value = payload[key_end:] if kind == _PUT else None
    return Record(seq, payload[_PAYLOAD.size : key_end], value), end


def open_log(fs: VFS, name: str) -> FileId:
    """Open the log, creating it if needed. Its name is durable on return."""
    file = fs.open(name) if name in fs.listdir() else fs.create(name)
    fs.fsync_dir()
    return file


def append_record(fs: VFS, file: FileId, record: Record, *, sync: bool) -> None:
    """Add one record. With `sync`, it is durable on return."""
    fs.append(file, encode(record))
    if sync and not bugs.active("M1"):
        fs.fsync(file)


def replay(fs: VFS, file: FileId) -> list[Record]:
    """Read records up to the first bad one and cut the log there."""
    data = fs.pread(file, 0, fs.size(file))
    records: list[Record] = []
    offset = 0
    while offset < len(data):
        try:
            record, offset = decode(data, offset)
        except BadRecord as bad:
            if bugs.active("M5") and bad.end is not None:
                offset = bad.end  # planted bug: skip the damaged record and carry on
                continue
            if not bugs.active("N1"):  # planted bug N1: leave the damaged tail in place
                fs.truncate(file, offset)
            break
        records.append(record)
    if bugs.active("N2"):  # planted bug N2: rewrite the whole log in place
        fs.truncate(file, 0)
        for record in records:
            fs.append(file, encode(record))
    fs.fsync(file)
    return records


decod = decode
