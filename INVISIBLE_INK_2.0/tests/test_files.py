import io
import zipfile

import pytest

from security.decryption import decrypt_payload
from security.encryption import encrypt_package
from security.errors import CorruptedPayloadError, InvalidInputError
from security.file_handler import (
    KIND_ARCHIVE, KIND_FILE, KIND_TEXT, package_files, package_text, sanitize_path, unpack_package,
)

PASSWORD = "files-password-1"


def test_text_roundtrip_unicode():
    result = unpack_package(package_text("héllo 世界 🔒"))
    assert result.kind == KIND_TEXT and result.text == "héllo 世界 🔒"


def test_empty_text_rejected():
    with pytest.raises(InvalidInputError):
        package_text("   ")


def test_single_file_roundtrip_keeps_name_and_bytes():
    data = bytes(range(256)) * 10
    result = unpack_package(package_files([("report final.pdf", data)]))
    assert result.kind == KIND_FILE
    assert result.files == [("report final.pdf", data)]


def test_multiple_files_become_zip_and_recover():
    files = [("a.txt", b"alpha"), ("b.docx", b"\x00\x01binary"), ("sub/c.png", b"png-bytes")]
    result = unpack_package(package_files(files))
    assert result.kind == KIND_ARCHIVE
    assert sorted(result.files) == sorted(files)
    with zipfile.ZipFile(io.BytesIO(result.content)) as archive:
        assert archive.testzip() is None


def test_duplicate_names_are_kept_apart():
    result = unpack_package(package_files([("same.txt", b"1"), ("same.txt", b"2")]))
    assert len(result.files) == 2 and len({n for n, _ in result.files}) == 2


def test_no_files_and_empty_file_rejected():
    with pytest.raises(InvalidInputError):
        package_files([])
    with pytest.raises(InvalidInputError):
        package_files([("empty.txt", b"")])


@pytest.mark.parametrize("name,expected", [
    ("../../etc/passwd", "etc/passwd"), ("C:\\Windows\\evil.exe", "Windows/evil.exe"),
    ("/abs/file.txt", "abs/file.txt"), ("..", "file"),
])
def test_path_sanitising(name, expected):
    assert sanitize_path(name) == expected


def test_encrypted_end_to_end_files():
    files = [("x.txt", b"xx"), ("y.zip", b"PK-not-real")]
    payload = encrypt_package(package_files(files), PASSWORD)
    result = unpack_package(decrypt_payload(payload, PASSWORD))
    assert sorted(result.files) == sorted(files) and result.integrity_ok


@pytest.mark.parametrize("bad", [b"", b"\x01", b"\x09" + b"\x00" * 40, b"\x01" + b"\x00" * 32 + b"\xff\xff"])
def test_invalid_recovered_data_rejected(bad):
    with pytest.raises(CorruptedPayloadError):
        unpack_package(bad)


def test_corrupt_zip_inside_archive_package():
    from security.file_handler import _build_package
    with pytest.raises(CorruptedPayloadError):
        unpack_package(_build_package(KIND_ARCHIVE, "hidden_files.zip", b"this is not a zip"))
