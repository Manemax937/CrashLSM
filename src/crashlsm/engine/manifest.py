"""The manifest: which log and which tables are live (docs/FLUSH.md).

File layout: crc u32 (of everything after it), then the manifest as compact JSON.
"""

import json
import struct
from dataclasses import dataclass
from zlib import crc32

from crashlsm.engine import bugs
from crashlsm.engine.sstable import table_name
from crashlsm.vfs.interface import VFS

MANIFEST = "MANIFEST"
TEMP = "MANIFEST.tmp"


class CorruptManifest(Exception):
    """The manifest file is not a whole, intact manifest."""


@dataclass(frozen=True)
class Manifest:
    wal: int  # number of the live log
    tables: tuple[int, ...]  # live tables, oldest first
    flushed_seq: int  # the last record that is inside a table
    next_number: int  # next free file number


def wal_name(number: int) -> str:
    return f"wal-{number:06d}"


def files_named(manifest: Manifest) -> set[str]:
    """Every file the manifest keeps alive. Anything else is garbage."""
    return {MANIFEST, wal_name(manifest.wal), *(table_name(n) for n in manifest.tables)}


def encode_manifest(manifest: Manifest) -> bytes:
    body = json.dumps(
        {
            "wal": manifest.wal,
            "tables": list(manifest.tables),
            "flushed_seq": manifest.flushed_seq,
            "next_number": manifest.next_number,
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    return struct.pack("<I", crc32(body)) + body


def decode_manifest(data: bytes) -> Manifest:
    if len(data) < 4:
        raise CorruptManifest("too short")
    (crc,) = struct.unpack_from("<I", data)
    body = data[4:]
    if crc32(body) != crc:
        raise CorruptManifest("checksum mismatch")
    try:
        fields = json.loads(body)
        tables = tuple(int(n) for n in fields["tables"])
        return Manifest(
            int(fields["wal"]), tables, int(fields["flushed_seq"]), int(fields["next_number"])
        )
    except (ValueError, KeyError, TypeError) as error:
        raise CorruptManifest("unreadable contents") from error


def read_manifest(fs: VFS) -> Manifest | None:
    """The current manifest, or None if there is none (a new database)."""
    if MANIFEST not in fs.listdir():
        return None
    file = fs.open(MANIFEST)
    return decode_manifest(fs.pread(file, 0, fs.size(file)))


def write_manifest(fs: VFS, manifest: Manifest) -> None:
    """Replace the manifest atomically. When this returns, the new one is durable."""
    data = encode_manifest(manifest)
    if bugs.active("M3"):  # planted bug M3: overwrite in place, no temp file and rename
        file = fs.open(MANIFEST) if MANIFEST in fs.listdir() else fs.create(MANIFEST)
        fs.truncate(file, 0)
        fs.append(file, data)
        fs.fsync(file)
        fs.fsync_dir()
        return
    file = fs.create(TEMP)
    fs.append(file, data)
    fs.fsync(file)
    fs.rename(TEMP, MANIFEST)
    if not bugs.active("M2"):  # planted bug M2: forget to sync the directory
        fs.fsync_dir()
