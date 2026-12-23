import struct
import zlib
from dataclasses import dataclass

from crashlsm.vfs.interface import VFS, FileId

_CRC = struct.Struct("<I")
_FIELDS = struct.Struct("<IQI")
_PAYLOAD = struct.Struct("<BI")
HEADER_SIZE = _CRC.size + _FIELDS.size
_PUT, DELETE = 1, 2


@dataclass(frozen=True)
class Record:
    seq: int
    key: bytes
    value: bytes | None


class BadRecord(Exception):
    def __init__(self, reason: str, end: int | None = None) -> None:
        super().__init__(reason)
        self.end = end


def encode(record: Record) -> bytes:
    kind = DELETE if record.value is None else _PUT
    value = b"" if record.value is None else record.value
    payload = _PAYLOAD.pack(kind, len(record.key)) + record.key + value
    fields = _FIELDS.pack(len(payload), record.seq, zlib.crc32(payload))
    return _CRC.pack(zlib.crc32(fields)) + fields + payload


def decode(data: bytes, offset: int) -> tuple[Record, int]:
    if offset < 0:
        raise BadRecord("invalid offset")
    start = offset + HEADER_SIZE
    if start > len(data):
        raise BadRecord("incomplete Header")
    fields = data[offset + _CRC.size : start]
    if _CRC.unpack_from(data, offset)[0] != zlib.crc32(fields):
        raise BadRecord("header checksum mismatch")
    length, seq, crc = _FIELDS.unpack(fields)
    end = start + length
    if end > len(data):
        raise BadRecord("incomplete payLoad")
    payload = data[start:end]
    if length < _PAYLOAD.size:
        raise BadRecord("payload too short", end)
    if zlib.crc32(payload) != crc:
        raise BadRecord("payload checksum mismatch", end)
    kind, key_length = _PAYLOAD.unpack_from(payload)
    key_end = _PAYLOAD.size + key_length
    if kind not in (_PUT, DELETE) or key_end > length:
        raise BadRecord("malformed payload", end)
    if kind == DELETE and key_end != length:
        raise BadRecord("malformed payload", end)
    value = payload[key_end:] if kind == _PUT else None
    return Record(seq, payload[_PAYLOAD.size : key_end], value), end


def open_log(fs: VFS, name: str) -> FileId:
    if name in fs.listdir():
        return fs.open(name)
    log = fs.create(name)
    fs.fsync_dir()
    return log


def append_record(fs: VFS, log: FileId, record: Record, *, sync: bool = False) -> None:
    fs.append(log, encode(record))
    if sync:
        fs.fsync(log)


def replay(fs: VFS, log: FileId) -> list[Record]:
    data = fs.pread(log, 0, fs.size(log))
    records: list[Record] = []
    offset = 0
    while offset < len(data):
        try:
            record, end = decode(data, offset)
        except BadRecord:
            fs.truncate(log, offset)
            fs.fsync(log)
            break
        records.append(record)
        offset = end
    return records


decod = decode
