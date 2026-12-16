"""AI tests use SYNTHETIC images only. Scores from these tests are NOT research results."""
import numpy as np
import pandas as pd
import pytest
from PIL import Image

import config
from ai import dataset as ds
from ai.errors import DatasetError, ModelNotTrainedError
from ai.feature_extraction import FEATURE_NAMES, extract_features
from ai.preprocessing import cnn_input, load_rgb_array
from tests.conftest import synthetic_image_array


@pytest.fixture
def tiny_dataset(tmp_path):
    """24 synthetic cover images + stego versions, written like the real dataset."""
    src = tmp_path / "src"
    src.mkdir()
    for i in range(24):
        Image.fromarray(synthetic_image_array(i)).save(src / f"img{i}.png")
    dataset_dir = tmp_path / "dataset"
    (dataset_dir / "cover").mkdir(parents=True)
    ds.prepare_cover_images(src, dataset_dir / "cover", dataset_dir / "cover_register.csv",
                            source_note="synthetic test images", min_side=64)
    ds.generate_stego_dataset(dataset_dir, ratios=(0.5, 1.0), seed=1)
    return dataset_dir


def test_feature_vector_shape_and_finite():
    features = extract_features(synthetic_image_array(1))
    assert features.shape == (len(FEATURE_NAMES),) and np.all(np.isfinite(features))


def test_features_respond_to_lsb_embedding():
    from security.steganography import embed_random_payload_array
    arr = synthetic_image_array(2)
    stego = embed_random_payload_array(arr, 1.0, np.random.default_rng(0))
    names = FEATURE_NAMES
    idx = names.index("R_lsb_ones")
    assert abs(extract_features(stego)[idx] - 0.5) < abs(extract_features(arr)[idx] - 0.5) + 0.2
    pov = names.index("R_pov_abs")
    assert extract_features(stego)[pov] < extract_features(arr)[pov]


def test_cnn_input_shape_and_range():
    x = cnn_input(synthetic_image_array(3, size=100))  # smaller than 128: padded
    assert x.shape == (128, 128, 9) and x.dtype == np.float32 and np.isfinite(x).all()


def test_dataset_generation_and_validation(tiny_dataset):
    df = ds.load_metadata(tiny_dataset)
    assert len(df) == 48 and set(df["label"]) == {0, 1}
    report = ds.validate_dataset(df, tiny_dataset)
    assert report["ok"] and report["covers"] == report["stegos"] == 24
    assert any("small" in w for w in report["warnings"])  # small-dataset warning shown


def test_validation_detects_missing_files(tiny_dataset):
    (tiny_dataset / "stego" / "stego_00001.png").unlink()
    report = ds.validate_dataset(ds.load_metadata(tiny_dataset), tiny_dataset)
    assert not report["ok"] and report["missing"]


def test_split_is_grouped_and_reproducible(tiny_dataset):
    df = ds.load_metadata(tiny_dataset)
    a = ds.assign_splits(df, seed=7)
    b = ds.assign_splits(df, seed=7)
    assert a["split"].equals(b["split"])
    assert (a.groupby("source_image_id")["split"].nunique() == 1).all()  # no leakage
    assert set(a["split"]) == {"train", "val", "test"}


def test_split_needs_enough_groups():
    df = pd.DataFrame({"source_image_id": ["a", "a", "b", "b"]})
    with pytest.raises(DatasetError):
        ds.assign_splits(df)


def test_random_forest_train_save_predict(tiny_dataset, tmp_path):
    from ai import prediction
    from ai.train_random_forest import train_random_forest
    out = tmp_path / "models" / "random_forest"
    metrics = train_random_forest(tiny_dataset, out, seed=1)
    assert (out / "model.joblib").exists() and 0.0 <= metrics["test"]["f1"] <= 1.0
    assert metrics["dataset"]["split_images"]["test"] > 0
    arr = load_rgb_array(tiny_dataset / "cover" / "cover_00001.png")
    result = prediction.predict_array(prediction.RF_NAME, arr, models_dir=tmp_path / "models")
    assert result["class_name"] in config.CLASS_NAMES
    assert abs(sum(result["scores"].values()) - 1.0) < 1e-6


def test_tampered_model_file_is_refused(tiny_dataset, tmp_path):
    from ai import prediction
    from ai.errors import AIModuleError
    from ai.train_random_forest import train_random_forest
    out = tmp_path / "models" / "random_forest"
    train_random_forest(tiny_dataset, out, seed=1)
    with open(out / "model.joblib", "ab") as handle:
        handle.write(b"tamper")
    prediction.clear_model_cache()
    with pytest.raises(AIModuleError):
        prediction.predict_array(prediction.RF_NAME, synthetic_image_array(1), models_dir=tmp_path / "models")


def test_untrained_model_gives_clear_error(tmp_path):
    from ai import prediction
    with pytest.raises(ModelNotTrainedError):
        prediction.predict_array(prediction.RF_NAME, synthetic_image_array(1), models_dir=tmp_path)
    assert not prediction.is_trained(prediction.CNN_NAME, tmp_path)


def test_cnn_architecture_and_prediction_pipeline(tiny_dataset, tmp_path):
    pytest.importorskip("tensorflow")
    from ai import prediction
    from ai.train_cnn import build_cnn, train_cnn
    model = build_cnn()
    assert model.output_shape == (None, 1)
    out = model.predict(np.stack([cnn_input(synthetic_image_array(1))]), verbose=0)
    assert out.shape == (1, 1) and 0.0 <= float(out[0, 0]) <= 1.0

    models_dir = tmp_path / "models"
    metrics = train_cnn(tiny_dataset, models_dir / "cnn", seed=1, epochs=1, batch_size=8)
    assert (models_dir / "cnn" / "model.keras").exists() and 0.0 <= metrics["test"]["f1"] <= 1.0
    result = prediction.predict_array(prediction.CNN_NAME, synthetic_image_array(2), models_dir=models_dir)
    assert result["class_name"] in config.CLASS_NAMES


def test_payload_experiment_runs_with_trained_rf(tiny_dataset, tmp_path):
    from ai.experiments import run_payload_experiments
    from ai.train_random_forest import train_random_forest
    models = tmp_path / "models"
    train_random_forest(tiny_dataset, models / "random_forest", seed=1)
    out = run_payload_experiments(ratios=(0.25, 0.5), max_images=5, dataset_dir=tiny_dataset,
                                  models_dir=models, seed=1, results_path=tmp_path / "res.json")
    assert set(out["results"]) == {"Random Forest"} and set(out["results"]["Random Forest"]) == {"0.25", "0.50"}
