import hashlib

from security.file_handler import package_files, package_text, unpack_package
from security.integrity import hashes_match, sha256_bytes, sha256_hex


def test_sha256_matches_hashlib():
    assert sha256_hex(b"abc") == hashlib.sha256(b"abc").hexdigest()


def test_hash_comparison():
    assert hashes_match(sha256_bytes(b"a"), sha256_bytes(b"a"))
    assert not hashes_match(sha256_bytes(b"a"), sha256_bytes(b"b"))


def test_integrity_flag_true_for_untouched_package():
    recovered = unpack_package(package_text("hello"))
    assert recovered.integrity_ok
    assert recovered.stored_sha256 == recovered.computed_sha256 == sha256_hex(b"hello")


def test_integrity_flag_false_when_content_modified():
    package = bytearray(package_files([("a.txt", b"original content")]))
    package[-1] ^= 0x01  # alter the file content but not the stored hash
    assert not unpack_package(bytes(package)).integrity_ok
