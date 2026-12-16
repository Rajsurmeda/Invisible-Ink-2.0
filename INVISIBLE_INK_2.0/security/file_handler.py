"""Packaging of secret text / files before encryption, and unpacking after.

Package layout (before encryption)::

    kind (1 byte) | SHA-256 of content (32) | name length (2) | name (UTF-8) | content

kind 1 = text message, 2 = single file, 3 = ZIP archive holding several files.
The SHA-256 of the original content is stored inside the (encrypted) package so
it can be compared with the hash of the recovered content.
"""
from __future__ import annotations

import io
import struct
import zipfile
from dataclasses import dataclass, field
from pathlib import PurePosixPath

import config
from security.errors import CorruptedPayloadError, InvalidInputError
from security.integrity import hashes_match, sha256_bytes

KIND_TEXT = 1
KIND_FILE = 2
KIND_ARCHIVE = 3
_VALID_KINDS = (KIND_TEXT, KIND_FILE, KIND_ARCHIVE)
_PREFIX = struct.Struct(">B32sH")
ARCHIVE_NAME = "hidden_files.zip"
MAX_PACKAGE_BYTES = config.MAX_HIDDEN_DATA_MB * 1024 * 1024


@dataclass
class RecoveredData:
    kind: int
    name: str
    content: bytes
    stored_sha256: str
    computed_sha256: str
    integrity_ok: bool
    files: list[tuple[str, bytes]] = field(default_factory=list)

    @property
    def is_text(self) -> bool:
        return self.kind == KIND_TEXT

    @property
    def text(self) -> str:
        return self.content.decode("utf-8", errors="replace")


def sanitize_path(name: str) -> str:
    """Return a safe relative path (no drive letters, no '..', no absolute paths)."""
    parts = []
    for part in name.replace("\\", "/").split("/"):
        part = part.strip().replace("\x00", "")
        if part in ("", ".", "..") or ":" in part:
            continue
        parts.append(part)
    return "/".join(parts) or "file"


def _build_package(kind: int, name: str, content: bytes) -> bytes:
    name_bytes = name.encode("utf-8")
    if len(name_bytes) > 1000:
        raise InvalidInputError("The file name is too long.")
    package = _PREFIX.pack(kind, sha256_bytes(content), len(name_bytes)) + name_bytes + content
    if len(package) > MAX_PACKAGE_BYTES:
        raise InvalidInputError(f"The data to hide is larger than {config.MAX_HIDDEN_DATA_MB} MB.")
    return package


def package_text(text: str) -> bytes:
    if not text or not text.strip():
        raise InvalidInputError("Please enter a secret message.")
    return _build_package(KIND_TEXT, "", text.encode("utf-8"))


def create_archive(files: list[tuple[str, bytes]]) -> bytes:
    """ZIP several files in memory, preserving names (and sub-folders if present)."""
    buffer = io.BytesIO()
    used: set[str] = set()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in files:
            safe = sanitize_path(name)
            candidate, counter = safe, 1
            while candidate in used:  # avoid duplicate names
                stem, dot, ext = safe.rpartition(".")
                candidate = f"{stem} ({counter}).{ext}" if dot else f"{safe} ({counter})"
                counter += 1
            used.add(candidate)
            archive.writestr(candidate, data)
    return buffer.getvalue()


def package_files(files: list[tuple[str, bytes]]) -> bytes:
    """Package one file as-is, or several files as a ZIP archive."""
    if not files:
        raise InvalidInputError("Please select at least one file to hide.")
    total = sum(len(data) for _, data in files)
    if total > MAX_PACKAGE_BYTES:
        raise InvalidInputError(f"The selected files are larger than {config.MAX_HIDDEN_DATA_MB} MB in total.")
    if any(len(data) == 0 for _, data in files):
        raise InvalidInputError("One of the selected files is empty.")
    if len(files) == 1:
        name, data = files[0]
        return _build_package(KIND_FILE, sanitize_path(name).split("/")[-1], data)
    return _build_package(KIND_ARCHIVE, ARCHIVE_NAME, create_archive(files))


def read_archive(content: bytes) -> list[tuple[str, bytes]]:
    """Safely read a ZIP archive (guards against zip bombs and path tricks)."""
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            infos = [i for i in archive.infolist() if not i.is_dir()]
            if sum(i.file_size for i in infos) > config.MAX_ARCHIVE_UNCOMPRESSED_MB * 1024 * 1024:
                raise CorruptedPayloadError("The recovered archive is unreasonably large.")
            return [(sanitize_path(i.filename), archive.read(i)) for i in infos]
    except zipfile.BadZipFile:
        raise CorruptedPayloadError("The recovered archive is not a valid ZIP file.") from None


def unpack_package(package: bytes) -> RecoveredData:
    """Decode a decrypted package and verify its SHA-256 integrity hash."""
    if len(package) < _PREFIX.size:
        raise CorruptedPayloadError("The recovered data is too short to be valid.")
    kind, stored_hash, name_len = _PREFIX.unpack(package[: _PREFIX.size])
    if kind not in _VALID_KINDS:
        raise CorruptedPayloadError("The recovered data has an unsupported type.")
    name_end = _PREFIX.size + name_len
    if name_end > len(package):
        raise CorruptedPayloadError("The recovered data is damaged (invalid name length).")
    try:
        name = package[_PREFIX.size : name_end].decode("utf-8")
    except UnicodeDecodeError:
        raise CorruptedPayloadError("The recovered file name is not valid text.") from None
    content = package[name_end:]
    computed = sha256_bytes(content)

    files: list[tuple[str, bytes]] = []
    if kind == KIND_FILE:
        files = [(sanitize_path(name).split("/")[-1], content)]
    elif kind == KIND_ARCHIVE:
        files = read_archive(content)

    return RecoveredData(
        kind=kind,
        name=sanitize_path(name) if name else "",
        content=content,
        stored_sha256=stored_hash.hex(),
        computed_sha256=computed.hex(),
        integrity_ok=hashes_match(stored_hash, computed),
        files=files,
    )
