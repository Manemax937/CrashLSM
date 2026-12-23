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

RECORDS = [Record(1, b"a", b"1"), Record(2, b"b", b"2"), Record(3, b"a", None)]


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


def test_replay_returns_records_in_order() -> None:
    fs = SimFS()
    log = open_log(fs, "wal")
    for record in RECORDS:
        append_record(fs, log, record, sync=False)
    assert replay(fs, log) == RECORDS


def test_replay_cuts_a_torn_tail() -> None:
    whole, torn = encode(RECORDS[0]), encode(RECORDS[1])[:-1]
    fs = SimFS(files={"wal": whole + torn})
    log = open_log(fs, "wal")
    assert replay(fs, log) == RECORDS[:1]
    assert fs.size(log) == len(whole)
    append_record(fs, log, RECORDS[2], sync=True)
    assert replay(fs, log) == [RECORDS[0], RECORDS[2]]


def test_replay_never_reads_past_a_bad_record() -> None:
    first, second, third = (encode(record) for record in RECORDS)
    damaged = second[:-1] + bytes([second[-1] ^ 0xFF])
    fs = SimFS(files={"wal": first + damaged + third})
    assert replay(fs, open_log(fs, "wal")) == RECORDS[:1]


def test_replay_makes_what_it_returns_durable() -> None:
    fs = SimFS()
    log = open_log(fs, "wal")
    append_record(fs, log, RECORDS[0], sync=False)
    replay(fs, log)
    assert fs.crash_image(fs.nothing_persisted()) == {"wal": encode(RECORDS[0])}
