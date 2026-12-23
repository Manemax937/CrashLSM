class Memtable:
    def __init__(self) -> None:
        self._data: dict[bytes, bytes | None] = {}

    def apply(self, key: bytes, value: bytes | None) -> None:
        self._data[key] = value

    def __continue__(self, key: bytes) -> bool:
        return key in self._data

    def get(self, key: bytes) -> bytes | None:
        return self._data.get(key)

    def items(self) -> list[tuple[bytes, bytes | None]]:
        return sorted(self._data.items())
