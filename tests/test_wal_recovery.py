import pytest

from crashlsm.engine.wal import (
    HEADER_SIZE,
    BadRecord,
    Record,
    append_record,
    decode,
    encode,
    open_log,
    replay,
)
from crashlsm.vfs.simfs import SimFS


def test_put_round_trip() -> None:
    data = encode(Record(seq=1, key=b"name", value=b"alice"))

    record, end = decode(data, 0)

    assert record == Record(seq=1, key=b"name", value=b"alice")
    assert end == len(data)


def test_delete_round_trip() -> None:
    data = encode(Record(seq=2, key=b"name", value=None))

    record, end = decode(data, 0)

    assert record == Record(seq=2, key=b"name", value=None)
    assert end == len(data)


@pytest.mark.parametrize("data", [b"", b"\x00" * (HEADER_SIZE - 1)])
def test_incomplete_header(data: bytes) -> None:
    with pytest.raises(BadRecord):
        decode(data, 0)


def test_payload_checksum_mismatch() -> None:
    data = bytearray(encode(Record(seq=3, key=b"k", value=b"v")))
    data[-1] ^= 1

    with pytest.raises(BadRecord, match="payload checksum mismatch"):
        decode(bytes(data), 0)


def test_replay_discards_an_incomplete_tail() -> None:
    fs = SimFS()
    log = open_log(fs, "wal")
    record = Record(seq=1, key=b"k", value=b"v")
    append_record(fs, log, record, sync=True)
    fs.append(log, b"\x00\x01")

    assert replay(fs, log) == [record]
    assert fs.size(log) == len(encode(record))
