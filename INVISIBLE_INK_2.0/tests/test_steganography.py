import io

import numpy as np
import pytest
from PIL import Image

from security.capacity import build_capacity_report, max_body_bytes
from security.decryption import decrypt_payload
from security.encryption import encrypt_package
from security.errors import (
    CapacityError, CorruptedPayloadError, InvalidImageError, NoHiddenDataError, WrongPasswordError,
)
from security.file_handler import package_files, package_text, unpack_package
from security.payload_format import HEADER_SIZE
from security.steganography import (
    count_changed_values, embed_payload, embed_random_payload_array, extract_payload,
    image_to_array, image_to_png_bytes, load_image,
)

PASSWORD = "stego-password-1"


def hide(png: bytes, package: bytes, password: str = PASSWORD) -> bytes:
    return image_to_png_bytes(embed_payload(load_image(png), encrypt_package(package, password)))


def reveal(png: bytes, password: str = PASSWORD):
    payload = extract_payload(load_image(png, require_png=True))
    return unpack_package(decrypt_payload(payload, password))


def test_text_hide_and_extract(png_bytes):
    stego = hide(png_bytes(), package_text("meet me at noon"))
    assert reveal(stego).text == "meet me at noon"


def test_multiple_files_hide_and_extract(png_bytes):
    files = [("one.txt", b"first"), ("two.pdf", b"%PDF-fake" * 20)]
    result = reveal(hide(png_bytes(200, 200), package_files(files)))
    assert sorted(result.files) == sorted(files) and result.integrity_ok


def test_rgba_image_alpha_preserved(png_bytes):
    original = png_bytes(80, 80, mode="RGBA")
    stego = hide(original, package_text("alpha test"))
    a = image_to_array(load_image(original))
    b = image_to_array(load_image(stego))
    assert a.shape[2] == 4 and np.array_equal(a[..., 3], b[..., 3])
    assert reveal(stego).text == "alpha test"


def test_only_least_significant_bits_change(png_bytes):
    original = load_image(png_bytes())
    stego = load_image(hide(png_bytes(), package_text("x" * 50)))
    diff = np.abs(image_to_array(original).astype(int) - image_to_array(stego).astype(int))
    assert diff.max() <= 1
    changed, total = count_changed_values(original, stego)
    assert 0 < changed < total


def test_wrong_password_on_image(png_bytes):
    stego = hide(png_bytes(), package_text("secret"))
    with pytest.raises(WrongPasswordError):
        reveal(stego, "not-the-password")


def test_plain_image_has_no_hidden_data(png_bytes):
    with pytest.raises(NoHiddenDataError):
        reveal(png_bytes())


def test_capacity_exceeded_is_rejected(png_bytes):
    big = package_files([("big.bin", b"\x07" * 3000)])
    payload = encrypt_package(big, PASSWORD)
    with pytest.raises(CapacityError):
        embed_payload(load_image(png_bytes(30, 30)), payload)


def test_capacity_report(png_bytes):
    report = build_capacity_report(100, 100, 1000)
    assert report.capacity_bytes == max_body_bytes(100, 100) == (100 * 100 * 3 - 136) // 8
    assert report.fits and report.remaining_bytes == report.capacity_bytes - report.required_bytes
    assert not build_capacity_report(10, 10, 5000).fits


def test_exact_capacity_boundary():
    width = height = 40
    capacity = max_body_bytes(width, height)
    fitting_package = capacity - 44  # package length that exactly fills the image
    rng = np.random.default_rng(0)
    img = Image.fromarray(rng.integers(0, 256, (height, width, 3), dtype=np.uint8))
    payload = encrypt_package(b"A" * fitting_package, PASSWORD)
    assert len(payload) - HEADER_SIZE == capacity
    stego = embed_payload(img, payload)
    assert extract_payload(stego) == payload
    with pytest.raises(CapacityError):
        embed_payload(img, encrypt_package(b"A" * (fitting_package + 1), PASSWORD))


def test_modified_image_is_detected(png_bytes):
    stego_img = load_image(hide(png_bytes(), package_text("tamper test")))
    arr = image_to_array(stego_img).copy()
    flat = arr[..., :3].reshape(-1)
    flat[200:1200] ^= 1  # flip many LSBs inside the body area
    arr[..., :3] = flat.reshape(arr.shape[0], arr.shape[1], 3)
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG")
    with pytest.raises((WrongPasswordError, CorruptedPayloadError)):
        reveal(buf.getvalue())


def test_damaged_header_length_does_not_read_past_image(png_bytes):
    stego_img = load_image(hide(png_bytes(40, 40), package_text("tiny")))
    arr = image_to_array(stego_img).copy()
    flat = arr[..., :3].reshape(-1)
    flat[40:72] = 1  # length field (bytes 5..8) set to 0xFFFFFFFF
    arr[..., :3] = flat.reshape(arr.shape[0], arr.shape[1], 3)
    with pytest.raises(CorruptedPayloadError):
        extract_payload(Image.fromarray(arr))


def test_invalid_images_rejected(png_bytes):
    with pytest.raises(InvalidImageError):
        load_image(b"")
    with pytest.raises(InvalidImageError):
        load_image(b"this is not an image")
    with pytest.raises(InvalidImageError):
        load_image(png_bytes()[:60])  # truncated PNG
    jpeg = io.BytesIO()
    Image.new("RGB", (50, 50), "red").save(jpeg, format="JPEG")
    with pytest.raises(InvalidImageError):
        load_image(jpeg.getvalue(), require_png=True)


def test_random_payload_embedding_changes_expected_fraction():
    arr = np.full((100, 100, 3), 100, dtype=np.uint8)
    out = embed_random_payload_array(arr, 0.5, np.random.default_rng(3))
    changed = np.count_nonzero(out != arr) / arr.size
    assert 0.15 < changed < 0.35  # about half of the 50% used positions flip


def test_embedding_does_not_modify_input_array():
    arr = np.full((60, 60, 3), 90, dtype=np.uint8)
    before = arr.copy()
    out = embed_random_payload_array(arr, 0.5, np.random.default_rng(1))
    assert np.array_equal(arr, before) and not np.array_equal(out, before)
