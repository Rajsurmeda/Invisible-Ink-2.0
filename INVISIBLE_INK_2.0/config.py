"""Central configuration for Invisible Ink 2.0."""
from __future__ import annotations

from pathlib import Path

APP_NAME = "Invisible Ink 2.0"
APP_SUBTITLE = "AI-Powered Secure File Hiding and Steganography Detection System"
APP_VERSION = "2.0.0"

# ---------------------------------------------------------------- paths
BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "dataset"
COVER_DIR = DATASET_DIR / "cover"
STEGO_DIR = DATASET_DIR / "stego"
METADATA_CSV = DATASET_DIR / "metadata.csv"
COVER_REGISTER_CSV = DATASET_DIR / "cover_register.csv"
MODELS_DIR = BASE_DIR / "models"
RF_DIR = MODELS_DIR / "random_forest"
CNN_DIR = MODELS_DIR / "cnn"
OUTPUT_DIR = BASE_DIR / "output"
EXPERIMENT_RESULTS_JSON = OUTPUT_DIR / "payload_experiments.json"

# ------------------------------------------------------- security limits
MAX_IMAGE_FILE_MB = 25            # largest accepted image upload
MAX_IMAGE_PIXELS = 10_000_000     # largest accepted image (width x height)
MAX_HIDDEN_DATA_MB = 20           # largest message/file package to hide
MAX_ARCHIVE_UNCOMPRESSED_MB = 100 # zip-bomb guard when unpacking recovered ZIPs
MIN_PASSWORD_LENGTH = 8

# Scrypt key-derivation parameters (about 32 MB of memory per derivation)
SCRYPT_N = 2 ** 15
SCRYPT_R = 8
SCRYPT_P = 1
SALT_SIZE = 16
NONCE_SIZE = 12
TAG_SIZE = 16

# --------------------------------------------------------------- AI / data
RANDOM_SEED = 42
SPLIT_RATIOS = (0.70, 0.15, 0.15)           # train / validation / test
PAYLOAD_RATIOS = (0.10, 0.25, 0.50, 0.75)   # fraction of LSB capacity used
MIN_COVER_SIDE = 128                        # smallest side accepted for dataset covers
DEFAULT_MAX_COVER_SIDE = 512                # covers are downscaled to this (saves CPU time)
MIN_RECOMMENDED_COVERS = 200                # below this we warn that results are unreliable
MIN_REQUIRED_COVERS = 10                    # below this training is refused
FEATURE_CROP = 1024                         # max side of the centre crop used for RF features

CNN_INPUT_SIZE = 128
CNN_EPOCHS = 15
CNN_BATCH_SIZE = 32

CLASS_NAMES = ("Cover Image", "Stego Image")  # label 0, label 1


def ensure_directories() -> None:
    """Create all runtime folders (safe to call repeatedly)."""
    for folder in (COVER_DIR, STEGO_DIR, RF_DIR, CNN_DIR, OUTPUT_DIR):
        folder.mkdir(parents=True, exist_ok=True)
