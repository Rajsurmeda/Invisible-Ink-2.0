import pytest

from security.decryption import decrypt_payload
from security.encryption import encrypt_package, encrypted_size
from security.errors import CorruptedPayloadError, InvalidInputError, NoHiddenDataError, WrongPasswordError
from security.payload_format import HEADER_SIZE

PASSWORD = "correct horse battery"


def test_roundtrip_with_correct_password():
    payload = encrypt_package(b"top secret", PASSWORD)
    assert decrypt_payload(payload, PASSWORD) == b"top secret"


def test_wrong_password_rejected():
    payload = encrypt_package(b"top secret", PASSWORD)
    with pytest.raises(WrongPasswordError):
        decrypt_payload(payload, "wrong password!!")


def test_short_password_rejected():
    with pytest.raises(InvalidInputError):
        encrypt_package(b"x", "short")


def test_unique_salt_and_nonce_each_time():
    a = encrypt_package(b"same message", PASSWORD)
    b = encrypt_package(b"same message", PASSWORD)
    assert a != b  # different salt, nonce and header seed


def test_ciphertext_does_not_contain_plaintext():
    payload = encrypt_package(b"VERY-RECOGNISABLE-PLAINTEXT", PASSWORD)
    assert b"VERY-RECOGNISABLE-PLAINTEXT" not in payload


def test_size_helper_matches_real_size():
    assert len(encrypt_package(b"a" * 123, PASSWORD)) == encrypted_size(123)


@pytest.mark.parametrize("index", [HEADER_SIZE + 3, HEADER_SIZE + 20, -5])
def test_tampered_ciphertext_detected(index):
    payload = bytearray(encrypt_package(b"integrity matters", PASSWORD))
    payload[index] ^= 0x01
    with pytest.raises(WrongPasswordError):
        decrypt_payload(bytes(payload), PASSWORD)


def test_tampered_header_seed_detected():
    payload = bytearray(encrypt_package(b"integrity matters", PASSWORD))
    payload[12] ^= 0x01  # inside the 8-byte seed
    with pytest.raises(WrongPasswordError):
        decrypt_payload(bytes(payload), PASSWORD)


def test_garbage_and_truncated_payloads():
    with pytest.raises(NoHiddenDataError):
        decrypt_payload(b"X" * 100, PASSWORD)
    payload = encrypt_package(b"hello", PASSWORD)
    with pytest.raises(CorruptedPayloadError):
        decrypt_payload(payload[:-4], PASSWORD)
