
from dataclasses import dataclass, field
import hashlib
from collections.abc import Iterable, Mapping
from crashlsm.vfs.interface import FileId
from collections.abc import Mapping
from crashlsm.vfs.models import POSIX_WEAK, Filler, PersistenceModel

SECTOR = 512

@dataclass(frozen = True)
class Op:
    kind : str
    name : str = ""
    dst : str = ""
    file : int = -1
    data : bytes = b""
    size : int = 0

@dataclass(frozen = True)
class NamespaceChange:
    kind : str
    name : str
    file : FileId
    dst : str = ""

    def apply(self, names : dict[str, FileId]) -> None:
        if self.kind == "create":
            names[self.name] = self.file
        elif self.kind == "unlink":
            names.pop(self.name, None)
        else:
            if names.get(self.name) == self.file:
                del names[self.name]
            names[self.dst] = self.file

@dataclass(frozen = True, order = True)
class Slot:
    kind: str
    file: int = -1
    index : int = -1
Choice = Mapping[Slot, int]


@dataclass(frozen=True, order = True)
class Slot:
    kind : str
    file : int = -1
    index : int = -1
Choice = Mapping[Slot, int]



@dataclass
class _File:
    volatile : bytearray = field(default_factory = bytearray)
    durable : bytes = b""
    sizes : list[int] = field(default_factory =lambda:[0])
    versions : dict[int, list[bytes]] = field(default_factory = dict)

    def sync(self) -> None:
        self.durable = bytes(self.volatile)
        self.sizes = [len(self.durable)]
        self.versions = {}

    def record(self, start: int, end : int) -> None:
        _push(self.sizes, len(self.volatile))
        for sector in range(start // SECTOR, (end + SECTOR - 1) // SECTOR):
              low = sector * SECTOR
              now = bytes(self.volatile[low: low + SECTOR])
              synced = self.durable[low : low + SECTOR]
              if sector in self.versions:
                  _push(self.versions[sector], now)
              elif now != synced:
                  self.versions[sector] = [synced , now]

def _push[T](history : list[T], value : T) -> None:
    if value in history[1:]:
        del history[history.index(value, 1)]
    if history[-1] != value:
        history.append(value)

def _filler(model : PersistenceModel,file : int, sector : int) -> bytes:
    if model.filler is Filler.ZEROS:
        return bytes (SECTOR)
    return hashlib.shake_256(f"{file} : {sector}".encode()).digest(SECTOR)



class SimFS:
    def __init__(
            self, model : PersistenceModel = POSIX_WEAK, files : Mapping[str, bytes] | None = None

    ) -> None:
        self.model = model
        self.initial = dict(files or {})
        self.trace : list[Op] = []
        self._files : dict[FileId, _File] = {}
        self._names : dict[str, FileId] = {}
        for name, content in sorted(self.initial.items()):
            file = FileId(len(self._files))
            self._files[file] = _File(bytearray(content), bytes(content), [len(content)])
            self._names[name] = file
        self._durable_names = dict(self._names)
        self._pending : list[NamespaceChange] = []

    def create(self, name :str) -> FileId:
        if not name or "/" in name:
            raise ValueError(f"Invalid name: {name!r}")
        if name in self._names:
            raise FileExistsError(len(self._files))
        file = FileId(len(self._files))
        self._files[file] = _File()
        self._names[name] = file
        self.trace.append(Op("create", name = name))
        self._change(NamespaceChange("create", name, file))
        return file

    def open(self, name: str) -> FileId:
        if name not in self._names:
            raise FileNotFoundError(name)
        return self._names[name]

    def append(self, file: FileId, data : bytes) -> None:
        state = self._files[file]
        start = len(state.volatile)
        state.volatile += data
        self.trace.append(Op("append", file = file, data = bytes(data)))
        if data:
            state.record(start, len(state.volatile))
        if self.model.immediate:
            state.sync()

    def pread(self, file : FileId, offset: int, length : int) -> bytes:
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

    def fsync(self, file : FileId) -> None:
        self._files[file].sync()
        self.trace.append(Op("fsync", file = file))

    def fsync_dir(self) -> None:
        self._durable_names = dict(self._names)
        self._pending = []
        self.trace.append(Op("fsync_dir"))

    def rename(self, src : str, dst: str)-> None:
        if not dst or "/" in dst:
            raise ValueError(f"invalid file name: {dst!r}")
        file = self.open(src)
        self.trace.append(Op("rename", name = src, dst = dst))
        if src == dst:
            return
        del self._names[src]
        self._names[dst] = file
        self._change(NamespaceChange("rename", src, file, dst))

    def unlink(self, name: str) -> None:
        file = self.open(name)
        del self._names[name]
        self.trace.append(Op("unlink", name = name))
        self._change(NamespaceChange("unlink", name, file))

    def listdir(self) -> list[str]:
        return sorted(self._names)

    def _change(self, change : NamespaceChange) -> None:
        if self.model.immediate:
            change.apply(self._durable_names)
        else:
            self._pending.append(change)

    def trace_hash(self) -> str:
        digest = hashlib.sha256(repr(sorted(self.initial.itmes())).encode())
        for op in self.trace:
            digest.update(repr(op).encode())
        return digest.hexdigest()

    @classmethod
    def replay(
        cls,
        ops: Iterable[Op],
        model: PersistenceModel = POSIX_WEAK,
        files: Mapping[str, bytes]| None = None,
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

#Crashes
