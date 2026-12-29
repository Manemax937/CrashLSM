import pytest

from crashlsm.engine.sstable import (
    INDEX_EVERY,
    CorruptTable,
    Hit,
    Items,
    encode_table,
    read_table,
    table_name,
    write_table,
)
from crashlsm.vfs.simfs import SimFS

ITEMS: list[tuple[bytes, bytes | None]] = [
    (b"apple", b"1"),
    (b"banana", None),
    (b"cherry", b"3" * 50),
    (b"date", b""),
]


def table_on_disk(items: Items) -> tuple[SimFS, str]:
    fs = SimFS()
    name = table_name(7)
    write_table(fs, name, items)
    return fs, name


def test_round_trip_keeps_order_values_and_tombstones() -> None:
    fs, name = table_on_disk(ITEMS)
    table = read_table(fs, name)
    assert table.items() == ITEMS
    assert table.count == 4


def test_lookup_distinguishes_a_value_a_tombstone_and_a_missing_key() -> None:
    fs, name = table_on_disk(ITEMS)
    table = read_table(fs, name)
    assert table.lookup(b"apple") == Hit(b"1")
    assert table.lookup(b"banana") == Hit(None)
    assert table.lookup(b"date") == Hit(b"")
    assert table.lookup(b"aaa") is None
    assert table.lookup(b"blueberry") is None
    assert table.lookup(b"zzz") is None


def test_lookup_works_across_every_index_block() -> None:
    many = [(f"key{n:04d}".encode(), f"value{n}".encode()) for n in range(5 * INDEX_EVERY + 3)]
    fs, name = table_on_disk(many)
    table = read_table(fs, name)
    for key, value in many:
        assert table.lookup(key) == Hit(value)
    assert table.lookup(b"key0000x") is None


def test_an_empty_table_is_valid() -> None:
    fs, name = table_on_disk([])
    table = read_table(fs, name)
    assert table.items() == []
    assert table.lookup(b"anything") is None


def test_unsorted_or_duplicate_keys_are_rejected() -> None:
    with pytest.raises(ValueError):
        encode_table([(b"b", b"1"), (b"a", b"2")])
    with pytest.raises(ValueError):
        encode_table([(b"a", b"1"), (b"a", b"2")])


def test_changing_any_single_byte_is_detected() -> None:
    good = encode_table(ITEMS)
    for position in range(len(good)):
        damaged = bytearray(good)
        damaged[position] ^= 0xFF
        fs = SimFS(files={"t": bytes(damaged)})
        with pytest.raises(CorruptTable):
            read_table(fs, "t")


def test_every_truncation_is_detected() -> None:
    good = encode_table(ITEMS)
    for cut in range(len(good)):
        with pytest.raises(CorruptTable):
            read_table(SimFS(files={"t": good[:cut]}), "t")


def test_zero_filled_file_is_not_a_table() -> None:
    with pytest.raises(CorruptTable):
        read_table(SimFS(files={"t": bytes(200)}), "t")


def test_a_written_table_survives_the_worst_crash() -> None:
    fs, name = table_on_disk(ITEMS)
    survivor = SimFS(files=fs.crash_image(fs.nothing_persisted()))
    assert read_table(survivor, name).items() == ITEMS
