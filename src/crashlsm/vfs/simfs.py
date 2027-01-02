import hashlib
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from typing import TypedDict

from crashlsm.vfs.interface import FileId
from crashlsm.vfs.models import POSIX_WEAK, Filler, PersistenceModel

SECTOR = 512


@dataclass(frozen=True)
class Op:
    kind: str
    name: str = ""
    dst: str = ""
    file: int = -1
    data: bytes = b""
    size: int = 0


@dataclass(frozen=True)
class NamespaceChange:
    kind: str
    name: str
    file: FileId
    dst: str = ""

    def apply(self, names: dict[str, FileId]) -> None:
        if self.kind == "create":
            names[self.name] = self.file
        elif self.kind == "unlink":
            names.pop(self.name, None)
        elif self.kind == "rename":
            if names.get(self.name) == self.file:
                del names[self.name]
            names[self.dst] = self.file
        else:
            raise ValueError(f"Unknown namespace change kind: {self.kind}")


@dataclass(frozen=True, order=True)
class Slot:
    kind: str
    file: int = -1
    index: int = -1


Choice = Mapping[Slot, int]


class VisualFile(TypedDict):
    file_id: int
    sectors: list[str]
    size: int
    size_state: str
    in_dir: str


class VisualSnapshot(TypedDict):
    files: dict[str, VisualFile]


@dataclass
class _File:
    volatile: bytearray = field(default_factory=bytearray)
    durable: bytes = b""
    sizes: list[int] = field(default_factory=lambda: [0])
    versions: dict[int, list[bytes]] = field(default_factory=dict)

    def sync(self) -> None:
        self.durable = bytes(self.volatile)
        self.sizes = [len(self.durable)]
        self.versions = {}

    def record(self, start: int, end: int) -> None:
        _push(self.sizes, len(self.volatile))
        for sector in range(start // SECTOR, (end + SECTOR - 1) // SECTOR):
            low = sector * SECTOR
            now = bytes(self.volatile[low : low + SECTOR])
            synced = self.durable[low : low + SECTOR]
            if sector in self.versions:
                _push(self.versions[sector], now)
            elif now != synced:
                self.versions[sector] = [synced, now]


def _push[T](history: list[T], value: T) -> None:
    if value in history[1:]:
        del history[history.index(value, 1)]
    if history[-1] != value:
        history.append(value)


def _filler(model: PersistenceModel, file: int, sector: int) -> bytes:
    if model.filler is Filler.ZEROS:
        return bytes(SECTOR)
    return hashlib.shake_256(f"{file}: {sector}".encode()).digest(SECTOR)


class SimFS:
    def __init__(
        self,
        model: PersistenceModel = POSIX_WEAK,
        files: Mapping[str, bytes] | None = None,
    ) -> None:
        self.model = model
        self.initial = dict(files or {})
        self.trace: list[Op] = []
        self._files: dict[FileId, _File] = {}
        self._names: dict[str, FileId] = {}
        for name, content in sorted(self.initial.items()):
            file = FileId(len(self._files))
            self._files[file] = _File(bytearray(content), bytes(content), [len(content)])
            self._names[name] = file
        self._durable_names = dict(self._names)
        self._pending: list[NamespaceChange] = []

    def create(self, name: str) -> FileId:
        if not name or "/" in name:
            raise ValueError(f"Invalid name: {name!r}")
        if name in self._names:
            raise FileExistsError(len(self._files))
        file = FileId(len(self._files))
        self._files[file] = _File()
        self._names[name] = file
        self.trace.append(Op("create", name=name))
        self._change(NamespaceChange("create", name, file))
        return file

    def open(self, name: str) -> FileId:
        if name not in self._names:
            raise FileNotFoundError(name)
        return self._names[name]

    def append(self, file: FileId, data: bytes) -> None:
        state = self._files[file]
        start = len(state.volatile)
        state.volatile += data
        self.trace.append(Op("append", file=file, data=bytes(data)))
        if data:
            state.record(start, len(state.volatile))
        if self.model.immediate:
            state.sync()

    def pread(self, file: FileId, offset: int, length: int) -> bytes:
        if offset < 0 or length < 0:
            raise ValueError("offset and length must be non-negative")
        return bytes(self._files[file].volatile[offset : offset + length])

    def size(self, file: FileId) -> int:
        return len(self._files[file].volatile)

    def truncate(self, file: FileId, size: int) -> None:
        if size < 0:
            raise ValueError("size must be non-negative")
        state = self._files[file]
        old = len(state.volatile)
        start, end = min(old, size), max(old, size)
        if size < old:
            del state.volatile[size:]
        else:
            state.volatile += bytes(size - old)
        self.trace.append(Op("truncate", file=file, size=size))
        if size != old:
            state.record(start, end)
        if self.model.immediate:
            state.sync()

    def fsync(self, file: FileId) -> None:
        self._files[file].sync()
        self.trace.append(Op("fsync", file=file))

    def fsync_dir(self) -> None:
        self._durable_names = dict(self._names)
        self._pending = []
        self.trace.append(Op("fsync_dir"))

    def rename(self, src: str, dst: str) -> None:
        if not dst or "/" in dst:
            raise ValueError(f"invalid file name: {dst!r}")
        file = self.open(src)
        self.trace.append(Op("rename", name=src, dst=dst))
        if src == dst:
            return
        del self._names[src]
        self._names[dst] = file
        self._change(NamespaceChange("rename", src, file, dst))

    def unlink(self, name: str) -> None:
        file = self.open(name)
        del self._names[name]
        self.trace.append(Op("unlink", name=name))
        self._change(NamespaceChange("unlink", name, file))

    def listdir(self) -> list[str]:
        return sorted(self._names)

    def _change(self, change: NamespaceChange) -> None:
        if self.model.immediate:
            change.apply(self._durable_names)
        else:
            self._pending.append(change)

    def trace_hash(self) -> str:
        digest = hashlib.sha256(repr(sorted(self.initial.items())).encode())
        for op in self.trace:
            digest.update(repr(op).encode())
        return digest.hexdigest()

    @classmethod
    def replay(
        cls,
        ops: Iterable[Op],
        model: PersistenceModel = POSIX_WEAK,
        files: Mapping[str, bytes] | None = None,
    ) -> "SimFS":
        fs = cls(model, files)
        for op in ops:
            file = FileId(op.file)
            match op.kind:
                case "create":
                    fs.create(op.name)
                case "append":
                    fs.append(file, op.data)
                case "truncate":
                    fs.truncate(file, op.size)
                case "fsync":
                    fs.fsync(file)
                case "fsync_dir":
                    fs.fsync_dir()
                case "rename":
                    fs.rename(op.name, op.dst)
                case "unlink":
                    fs.unlink(op.name)
                case _:
                    raise ValueError(f"Unknown operation kind: {op.kind}")
        return fs

    def slots(self) -> dict[Slot, int]:
        slots: dict[Slot, int] = {}
        if self._pending:
            if self.model.ordered_namespace:
                slots[Slot("name")] = len(self._pending) + 1
            else:
                slots.update({Slot("name", index=i): 2 for i in range(len(self._pending))})

        reachable = set(self._durable_names.values()) | {change.file for change in self._pending}
        for file in sorted(reachable):
            state = self._files[file]
            if len(state.sizes) > 1:
                slots[Slot("size", file)] = len(state.sizes)
            for sector, history in sorted(state.versions.items()):
                if len(history) > 1:
                    slots[Slot("sector", file, sector)] = len(history)
        return slots

    def nothing_persisted(self) -> dict[Slot, int]:
        return dict.fromkeys(self.slots(), 0)

    def everything_persisted(self) -> dict[Slot, int]:
        return {slot: count - 1 for slot, count in self.slots().items()}

    def crash_image(self, choice: Choice) -> dict[str, bytes]:
        names = self._names_for_choice(choice)
        return {name: self._content(file, choice) for name, file in sorted(names.items())}

    def visual_snapshot(self, choice: Choice | None = None) -> VisualSnapshot:
        """Return a read-only, display-oriented view of file and namespace persistence."""
        selected = self._names if choice is None else self._names_for_choice(choice)
        candidates = set(self._names) | set(self._durable_names) | set(selected)
        files: dict[str, VisualFile] = {}
        for name in sorted(candidates):
            file = selected.get(name)
            if file is None:
                file = self._names.get(name, self._durable_names.get(name))
            if file is None:
                continue
            state = self._files[file]
            if choice is None:
                content = bytes(state.volatile)
                durable = state.durable
                size_state = "D" if len(content) == len(durable) else "M"
                sector_count = (max(len(content), len(durable)) + SECTOR - 1) // SECTOR
                sectors = [
                    "D"
                    if content[i * SECTOR : (i + 1) * SECTOR]
                    == durable[i * SECTOR : (i + 1) * SECTOR]
                    else "M"
                    for i in range(sector_count)
                ]
                in_dir = (
                    "D"
                    if self._durable_names.get(name) == file
                    else "M"
                    if self._names.get(name) == file
                    else "D"
                )
            else:
                content = self._content(file, choice)
                volatile = bytes(state.volatile)
                size_state = "D" if len(content) == len(volatile) else "L"
                sector_count = (max(len(content), len(volatile)) + SECTOR - 1) // SECTOR
                sectors = [
                    "D"
                    if content[i * SECTOR : (i + 1) * SECTOR]
                    == volatile[i * SECTOR : (i + 1) * SECTOR]
                    else "L"
                    for i in range(sector_count)
                ]
                in_dir = "D" if selected.get(name) == file else "L"
            files[name] = {
                "file_id": int(file),
                "sectors": sectors,
                "size": len(content),
                "size_state": size_state,
                "in_dir": in_dir,
            }
        return {"files": files}

    def _names_for_choice(self, choice: Choice) -> dict[str, FileId]:
        slots = self.slots()
        if choice.keys() != slots.keys():
            raise ValueError("choice must decide every pending slot and no others")
        if any(not 0 <= choice[slot] < count for slot, count in slots.items()):
            raise ValueError("Choice option out of range")

        names = dict(self._durable_names)
        for i, change in enumerate(self._pending):
            if self.model.ordered_namespace:
                persisted = i < choice[Slot("name")]
            else:
                persisted = choice[Slot("name", index=i)] == 1
            if persisted:
                change.apply(names)
        return names

    def _content(self, file: FileId, choice: Choice) -> bytes:
        state = self._files[file]
        size = state.sizes[choice.get(Slot("size", file), 0)]
        out = bytearray()
        for sector in range((size + SECTOR - 1) // SECTOR):
            history = state.versions.get(sector)
            if history is None:
                data = state.durable[sector * SECTOR : (sector + 1) * SECTOR]
            else:
                data = history[choice.get(Slot("sector", file, sector), 0)]
            filler = _filler(self.model, file, sector)
            out.extend(data + filler[len(data) :])
        return bytes(out[:size])
