import pytest

from crashlsm.engine.wal import HEADER_SIZE, BadRecord, Record, decode, encode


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
