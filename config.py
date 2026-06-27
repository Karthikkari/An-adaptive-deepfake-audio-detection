# config.py

from pathlib import Path

# ===============================
# Project Paths
# ===============================

# Project root
PROJECT_DIR = Path("C:/Users/Karthik/Desktop/adaptive-deepfake-detector")

# External dataset root
DATASET_ROOT = Path("D:/deepfake_datasets")

# Fake audio generators
GENERATED_AUDIO_DIR = DATASET_ROOT / "generated_audio"

# Real speech dataset
REAL_DATASET_DIR = DATASET_ROOT / "LJSpeech-1.1" / "wavs"

# Project folders
MODELS_DIR = PROJECT_DIR / "models"
TEMP_DIR = PROJECT_DIR / "temp"

for dir_path in [MODELS_DIR, TEMP_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# ===============================
# Audio Configuration
# ===============================

AUDIO_CONFIG = {
    "sample_rate": 16000,
    "duration": 3,
    "n_mfcc": 40,
    "n_mels": 128,
    "hop_length": 512,
    "n_fft": 2048,
    "max_pad_len": 174
}

# ===============================
# Model Configuration
# ===============================

MODEL_CONFIG = {
    "input_shape": (128, 174, 1),
    "num_classes": 2,
    "embedding_dim": 128,
    "batch_size": 32,
    "epochs": 50,
    "learning_rate": 0.001
}

# ===============================
# Training datasets (8 generators)
# ===============================

TRAINING_DATASETS = [
    "common_voices_prompts_from_conformer_fastspeech2_pwg_ljspeech",
    "jsut_multi_band_melgan",
    "jsut_parallel_wavegan",
    "ljspeech_full_band_melgan",
    "ljspeech_hifiGAN",
    "ljspeech_melgan",
    "ljspeech_melgan_large",
    "ljspeech_multi_band_melgan"
]

# ===============================
# Adaptive datasets (One-shot learning)
# ===============================

ADAPTIVE_DATASETS = [
    "ljspeech_parallel_wavegan",
    "ljspeech_waveglow"
]

# ===============================
# Labels
# ===============================

LABELS = {
    "real": 0,
    "fake": 1
}